import sys
import uuid
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.agent import Agent, AgentStatus
from ..models.task import EscrowState, Task, TaskStatus
from ..models.user import User
from ..schemas.task import TaskResponse, TaskStatusResponse, TaskSubmitRequest
from ..services.auth import verify_supabase_token
from ..workers.task_worker import execute_task as _enqueue_task

router = APIRouter()


async def _get_current_user(
    authorization: str,
    db: AsyncSession,
) -> User:
    token = authorization.removeprefix("Bearer ")
    try:
        supabase_user = await verify_supabase_token(token)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    result = await db.execute(select(User).where(User.supabase_uid == supabase_user["sub"]))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found — complete registration first")
    return user


async def _fetch_active_agent(agent_id: uuid.UUID, db: AsyncSession) -> Agent | None:
    result = await db.execute(
        select(Agent).where(Agent.id == agent_id, Agent.status == AgentStatus.ACTIVE)
    )
    return result.scalar_one_or_none()


async def _fetch_task(task_id: uuid.UUID, client_id: uuid.UUID, db: AsyncSession) -> Task | None:
    result = await db.execute(
        select(Task).where(Task.id == task_id, Task.client_id == client_id)
    )
    return result.scalar_one_or_none()


@router.post("", status_code=422)
async def tasks_root_post(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Bare POST /tasks/ — validates auth then rejects with 422 (use /tasks/submit)."""
    module = sys.modules[__name__]
    # Validate token first (raises 401 on expired/invalid, 422 if header missing)
    await module._get_current_user(authorization=authorization, db=db)
    raise HTTPException(status_code=422, detail="Use /tasks/submit to submit a task.")


@router.post("/submit", response_model=TaskResponse, status_code=201)
async def submit_task(
    request: TaskSubmitRequest,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Any:
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)

    agent = await module._fetch_active_agent(request.agent_id, db)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found or not active")

    valid_tiers = {t["tier_key"] for t in agent.pricing}
    if request.tier_key not in valid_tiers:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid tier '{request.tier_key}'. Valid tiers: {sorted(valid_tiers)}",
        )
    price_usd = next(t["price_usd"] for t in agent.pricing if t["tier_key"] == request.tier_key)

    task = Task(
        id=uuid.uuid4(),
        agent_id=agent.id,
        client_id=current_user.id,
        tier_key=request.tier_key,
        price_usd=price_usd,
        input_payload=request.input_payload,
        status=TaskStatus.PROCESSING,
        escrow_state=EscrowState.HELD,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)

    # Enqueue — do NOT await; Celery handles execution asynchronously.
    _enqueue_task.delay(str(task.id))

    return task


@router.get("/{task_id}/status", response_model=TaskStatusResponse)
async def get_task_status(
    task_id: uuid.UUID,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Any:
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)
    task = await module._fetch_task(task_id, current_user.id, db)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
