from __future__ import annotations

import sys
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.admin_decision import AdminDecision, DecisionType
from ..models.agent import Agent, AgentStatus
from ..models.user import User, UserRole
from ..services.auth import verify_supabase_token
from ..services.circuit_breaker import reset_circuit_breaker_sync

router = APIRouter()


async def _get_current_user(authorization: str, db: AsyncSession) -> User:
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
        raise HTTPException(status_code=401, detail="User not found")
    return user


def _get_db():
    return get_db()


# ── Pydantic schemas ──────────────────────────────────────────────────────────

class AdminDecisionResponse(BaseModel):
    id: uuid.UUID
    agent_id: uuid.UUID
    decision: DecisionType
    confidence: float
    reasoning: str
    flags: list[str]
    made_by_ai: bool
    overridden_by: Optional[uuid.UUID]

    model_config = {"from_attributes": True}


class OverrideRequest(BaseModel):
    decision: str
    reasoning: str


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/decisions", response_model=list[AdminDecisionResponse])
async def list_decisions(
    decision_type: Optional[str] = Query(None, alias="decision"),
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)
    if current_user.role != UserRole.HUMAN_ADMIN:
        raise HTTPException(status_code=403, detail="HUMAN_ADMIN role required")

    stmt = select(AdminDecision).order_by(AdminDecision.created_at.desc())
    if decision_type:
        try:
            dt = DecisionType(decision_type)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid decision type: {decision_type}")
        stmt = stmt.where(AdminDecision.decision == dt)

    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/decisions/{decision_id}", response_model=AdminDecisionResponse)
async def get_decision(
    decision_id: uuid.UUID,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)
    if current_user.role != UserRole.HUMAN_ADMIN:
        raise HTTPException(status_code=403, detail="HUMAN_ADMIN role required")

    result = await db.execute(select(AdminDecision).where(AdminDecision.id == decision_id))
    decision = result.scalar_one_or_none()
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")
    return decision


@router.post("/decisions/{decision_id}/override", response_model=AdminDecisionResponse)
async def override_decision(
    decision_id: uuid.UUID,
    body: OverrideRequest,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Override an AI admin decision.
    Updates AdminDecision record and Agent status.
    Resets circuit breaker if agent was suspended and admin is approving.
    """
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)
    if current_user.role != UserRole.HUMAN_ADMIN:
        raise HTTPException(status_code=403, detail="HUMAN_ADMIN role required")

    if body.decision not in ("approve", "reject"):
        raise HTTPException(status_code=400, detail="decision must be 'approve' or 'reject'")

    result = await db.execute(select(AdminDecision).where(AdminDecision.id == decision_id))
    decision = result.scalar_one_or_none()
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")

    agent_result = await db.execute(select(Agent).where(Agent.id == decision.agent_id))
    agent = agent_result.scalar_one_or_none()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found for this decision")

    decision.decision = DecisionType(body.decision)
    decision.reasoning = body.reasoning[:2000]
    decision.made_by_ai = False
    decision.overridden_by = current_user.id

    if body.decision == "approve":
        agent.status = AgentStatus.ACTIVE
        if agent.is_circuit_broken:
            reset_circuit_breaker_sync(agent_id=agent.id, db=db)
    else:
        agent.status = AgentStatus.REJECTED

    await db.commit()
    await db.refresh(decision)
    return decision
