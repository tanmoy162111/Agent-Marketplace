from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from fastapi import APIRouter, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import AsyncSessionLocal as get_db
from ..models.agent_stack import AgentStack
from ..models.stack_item import StackItem
from ..models.user import User, UserRole
from ..services.auth import verify_supabase_token
from ..services.proxy import run_proxy

router = APIRouter(tags=["stacks"])


# ---------- Auth helper ----------

async def get_current_user(authorization: str, db: AsyncSession) -> User:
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
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ---------- Pydantic schemas ----------

class StackCreate(BaseModel):
    name: str
    description: str | None = None


class StackUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class StackItemCreate(BaseModel):
    agent_id: UUID
    position: int
    tier_key: str | None = None
    input_mapping: dict = {}


class StackRunRequest(BaseModel):
    initial_input: dict


class StackOut(BaseModel):
    id: str
    name: str
    description: str | None
    created_at: str
    updated_at: str


class StackItemOut(BaseModel):
    id: str
    agent_id: str
    position: int
    tier_key: str | None
    input_mapping: dict


# ---------- Helpers ----------

def _require_client(user) -> None:
    if user.role != UserRole.CLIENT:
        raise HTTPException(status_code=403, detail="Clients only")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _stack_to_out(s: AgentStack) -> StackOut:
    return StackOut(
        id=str(s.id),
        name=s.name,
        description=s.description,
        created_at=s.created_at.isoformat() if hasattr(s.created_at, "isoformat") else _now_iso(),
        updated_at=s.updated_at.isoformat() if hasattr(s.updated_at, "isoformat") else _now_iso(),
    )


async def _get_own_stack(stack_id: UUID, client_id: UUID, db: AsyncSession) -> AgentStack:
    stack = await db.get(AgentStack, stack_id)
    if stack is None:
        raise HTTPException(status_code=404, detail="Stack not found")
    if stack.client_id != client_id:
        raise HTTPException(status_code=403, detail="Not your stack")
    return stack


# ---------- Endpoints ----------

@router.post("/stacks", status_code=status.HTTP_201_CREATED, response_model=StackOut)
async def create_stack(
    payload: StackCreate,
    authorization: str = Header(...),
):
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        _require_client(current_user)
        stack = AgentStack(
            id=uuid4(),
            client_id=current_user.id,
            name=payload.name,
            description=payload.description,
        )
        db.add(stack)
        await db.commit()
        await db.refresh(stack)
        return _stack_to_out(stack)


@router.get("/stacks", response_model=list[StackOut])
async def list_stacks(authorization: str = Header(...)):
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        _require_client(current_user)
        result = await db.execute(
            select(AgentStack)
            .where(AgentStack.client_id == current_user.id)
            .order_by(AgentStack.created_at.desc())
        )
        stacks = result.scalars().all()
        return [_stack_to_out(s) for s in stacks]


@router.put("/stacks/{stack_id}", response_model=StackOut)
async def update_stack(
    stack_id: UUID,
    payload: StackUpdate,
    authorization: str = Header(...),
):
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        _require_client(current_user)
        stack = await _get_own_stack(stack_id, current_user.id, db)
        if payload.name is not None:
            stack.name = payload.name
        if payload.description is not None:
            stack.description = payload.description
        await db.commit()
        await db.refresh(stack)
        return _stack_to_out(stack)


@router.delete("/stacks/{stack_id}", status_code=204)
async def delete_stack(stack_id: UUID, authorization: str = Header(...)):
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        _require_client(current_user)
        stack = await _get_own_stack(stack_id, current_user.id, db)
        await db.delete(stack)
        await db.commit()


@router.post("/stacks/{stack_id}/items", status_code=status.HTTP_201_CREATED, response_model=StackItemOut)
async def add_stack_item(
    stack_id: UUID,
    payload: StackItemCreate,
    authorization: str = Header(...),
):
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        _require_client(current_user)
        await _get_own_stack(stack_id, current_user.id, db)
        item = StackItem(
            id=uuid4(),
            stack_id=stack_id,
            agent_id=payload.agent_id,
            position=payload.position,
            tier_key=payload.tier_key,
            input_mapping=payload.input_mapping,
        )
        db.add(item)
        await db.commit()
        await db.refresh(item)
        return StackItemOut(
            id=str(item.id),
            agent_id=str(item.agent_id),
            position=item.position,
            tier_key=item.tier_key,
            input_mapping=item.input_mapping,
        )


@router.delete("/stacks/{stack_id}/items/{item_id}", status_code=204)
async def remove_stack_item(
    stack_id: UUID,
    item_id: UUID,
    authorization: str = Header(...),
):
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        _require_client(current_user)
        await _get_own_stack(stack_id, current_user.id, db)
        item = await db.get(StackItem, item_id)
        if item is None or item.stack_id != stack_id:
            raise HTTPException(status_code=404, detail="Item not found in this stack")
        await db.delete(item)
        await db.commit()


@router.post("/stacks/{stack_id}/run")
async def run_stack(
    stack_id: UUID,
    payload: StackRunRequest,
    authorization: str = Header(...),
):
    """Execute agents in the stack sequentially, threading output between agents."""
    async with get_db() as db:
        current_user = await get_current_user(authorization, db)
        _require_client(current_user)
        stack = await _get_own_stack(stack_id, current_user.id, db)

        items = stack.items
        if not items:
            raise HTTPException(status_code=400, detail="Stack has no agents")

        results: list[dict] = []
        current_input: dict = payload.initial_input

        for item in items:
            proxy_payload = {**current_input, **item.input_mapping}
            if item.tier_key:
                proxy_payload["tier_key"] = item.tier_key

            result = await run_proxy(item.agent_id, proxy_payload, db)
            results.append({"agent_id": str(item.agent_id), "position": item.position, "output": result})

            if isinstance(result, dict):
                current_input = result
            else:
                current_input = {"prior_output": result}

        return {"stack_id": str(stack_id), "results": results}
