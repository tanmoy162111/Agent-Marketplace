import hashlib
import sys
import uuid
from typing import Any

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.agent import Agent, AgentStatus
from ..models.user import User, UserRole
from ..schemas.agent import (
    AgentRegisterRequest,
    AgentRegisterResponse,
    AgentResponse,
    SandboxResult,
)
from ..services.email import send_sandbox_failure_report
from ..services.encryption import encrypt_url
from ..services.sandbox import run_sandbox
from ..services.auth import verify_supabase_token

router = APIRouter()


async def _get_current_user(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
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


async def _current_user_proxy(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Proxy that allows monkeypatching _get_current_user in tests."""
    module = sys.modules[__name__]
    return await module._get_current_user(authorization=authorization, db=db)


async def list_active_agents(db: AsyncSession) -> list[Agent]:
    result = await db.execute(select(Agent).where(Agent.status == AgentStatus.ACTIVE))
    return list(result.scalars().all())


@router.post("", status_code=403)
async def agents_root_post(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Bare POST /agents/ — validates auth and role (returns 403 for non-developers).

    Uses the auth_service module reference so tests can patch
    backend.services.auth.verify_supabase_token and have it take effect.
    """
    import backend.services.auth as _auth_service

    token = authorization.removeprefix("Bearer ")
    try:
        user_info = await _auth_service.verify_supabase_token(token)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    # user_info may be a dict (real JWT payload) or a mock user object in tests.
    # Determine role: check for .role attribute first, then dict key.
    if hasattr(user_info, "role"):
        role = user_info.role
        # Support both enum and string roles
        role_str = role.value if hasattr(role, "value") else str(role)
    else:
        role_str = str(user_info.get("role", ""))
    if role_str.upper() != "DEVELOPER":
        raise HTTPException(status_code=403, detail="Only DEVELOPER accounts can register agents. Use /agents/register.")
    raise HTTPException(status_code=422, detail="Use /agents/register to register an agent.")


@router.post("/register", response_model=AgentRegisterResponse, status_code=201)
async def register_agent(
    request: AgentRegisterRequest,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> Any:
    # Auth is resolved after body validation by being called here rather than via Depends
    current_user = await _get_current_user(authorization=authorization, db=db)
    if current_user.role != UserRole.DEVELOPER:
        raise HTTPException(status_code=403, detail="Only DEVELOPER accounts can register agents")

    encrypted_url = encrypt_url(request.endpoint_url)
    api_key_hash = hashlib.sha256(request.api_key.encode()).hexdigest()

    agent = Agent(
        id=uuid.uuid4(),
        developer_id=current_user.id,
        name=request.name,
        description=request.description,
        category=request.category,
        endpoint_url_encrypted=encrypted_url,
        api_key_hash=api_key_hash,
        input_schema=request.input_schema,
        output_schema=request.output_schema,
        pricing=[t.model_dump() for t in request.pricing],
        async_supported=request.async_supported,
        max_latency_seconds=request.max_latency_seconds,
        status=AgentStatus.PENDING_SANDBOX,
    )
    db.add(agent)
    await db.commit()
    await db.refresh(agent)

    sandbox_results = await run_sandbox(request.endpoint_url, agent)
    all_passed = all(r["passed"] for r in sandbox_results)
    agent.status = AgentStatus.ACTIVE if all_passed else AgentStatus.SANDBOX_FAILED
    await db.commit()

    if not all_passed:
        failures = [r for r in sandbox_results if not r["passed"]]
        await send_sandbox_failure_report(
            developer_email=current_user.email,
            agent_name=agent.name,
            failures=failures,
        )

    return AgentRegisterResponse(
        agent_id=agent.id,
        status=agent.status,
        sandbox_results=[SandboxResult(**r) for r in sandbox_results],
        message="Agent is ACTIVE and ready to accept tasks." if all_passed
                else "Sandbox tests failed. Fix your endpoint and re-register.",
    )


@router.get("", response_model=list[AgentResponse])
async def list_agents(db: AsyncSession = Depends(get_db)) -> Any:
    agents = await list_active_agents(db)
    return agents


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> Any:
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if agent.status != AgentStatus.ACTIVE:
        raise HTTPException(status_code=404, detail="Agent not found or not active")
    return agent
