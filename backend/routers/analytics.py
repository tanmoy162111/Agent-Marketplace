from __future__ import annotations

import sys
import uuid
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models.agent import Agent
from ..models.task import Task, TaskStatus, EscrowState
from ..models.user import User, UserRole
from ..services.auth import verify_supabase_token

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


# ── Response schemas ──────────────────────────────────────────────────────────

class TierConversion(BaseModel):
    tier_key: str
    total_tasks: int
    completed_tasks: int
    conversion_rate: float


class FailureEntry(BaseModel):
    task_id: uuid.UUID
    agent_id: uuid.UUID
    error_message: str | None
    created_at: datetime


class DeveloperAnalyticsResponse(BaseModel):
    total_earnings: float
    tasks_last_7d: int
    tasks_last_30d: int
    error_rate_24h: float
    is_circuit_broken: bool
    conversion_by_tier: list[TierConversion]
    retention_rate: float
    t4_failures: list[FailureEntry]


# ── Endpoint ──────────────────────────────────────────────────────────────────

@router.get("/developer", response_model=DeveloperAnalyticsResponse)
async def developer_analytics(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
) -> DeveloperAnalyticsResponse:
    """Returns aggregated analytics for the authenticated developer across all their agents."""
    module = sys.modules[__name__]
    current_user = await module._get_current_user(authorization=authorization, db=db)
    if current_user.role != UserRole.DEVELOPER:
        raise HTTPException(status_code=403, detail="DEVELOPER role required")

    now = datetime.now(timezone.utc)
    cutoff_7d = now - timedelta(days=7)
    cutoff_30d = now - timedelta(days=30)

    agents_result = await db.execute(
        select(Agent).where(Agent.developer_id == current_user.id)
    )
    agents: list[Agent] = agents_result.scalars().all()
    agent_ids = [a.id for a in agents]

    if not agent_ids:
        return DeveloperAnalyticsResponse(
            total_earnings=0.0,
            tasks_last_7d=0,
            tasks_last_30d=0,
            error_rate_24h=0.0,
            is_circuit_broken=False,
            conversion_by_tier=[],
            retention_rate=0.0,
            t4_failures=[],
        )

    earnings_result = await db.execute(
        select(func.coalesce(func.sum(Task.price_usd), 0.0)).where(
            Task.agent_id.in_(agent_ids),
            Task.escrow_state == EscrowState.RELEASED,
        )
    )
    total_earnings: float = float(earnings_result.scalar() or 0.0)

    tasks_7d_result = await db.execute(
        select(func.count()).where(
            Task.agent_id.in_(agent_ids),
            Task.created_at >= cutoff_7d,
        )
    )
    tasks_last_7d: int = tasks_7d_result.scalar() or 0

    tasks_30d_result = await db.execute(
        select(func.count()).where(
            Task.agent_id.in_(agent_ids),
            Task.created_at >= cutoff_30d,
        )
    )
    tasks_last_30d: int = tasks_30d_result.scalar() or 0

    avg_error_rate = (
        sum(a.error_rate_24h for a in agents) / len(agents) if agents else 0.0
    )
    is_circuit_broken = any(a.is_circuit_broken for a in agents)

    tiers_result = await db.execute(
        select(Task.tier_key, Task.status).where(
            Task.agent_id.in_(agent_ids),
            Task.created_at >= cutoff_30d,
        )
    )
    tier_rows = tiers_result.all()

    tier_totals: dict[str, dict[str, int]] = {}
    for tier_key, status in tier_rows:
        if tier_key not in tier_totals:
            tier_totals[tier_key] = {"total": 0, "completed": 0}
        tier_totals[tier_key]["total"] += 1
        if status == TaskStatus.COMPLETED:
            tier_totals[tier_key]["completed"] += 1

    conversion_by_tier = [
        TierConversion(
            tier_key=tk,
            total_tasks=v["total"],
            completed_tasks=v["completed"],
            conversion_rate=round(v["completed"] / v["total"], 4) if v["total"] > 0 else 0.0,
        )
        for tk, v in sorted(tier_totals.items())
    ]

    clients_result = await db.execute(
        select(Task.client_id, func.count(Task.id).label("task_count")).where(
            Task.agent_id.in_(agent_ids),
            Task.created_at >= cutoff_30d,
        ).group_by(Task.client_id)
    )
    client_rows = clients_result.all()
    total_clients = len(client_rows)
    repeat_clients = sum(1 for _, cnt in client_rows if cnt > 1)
    retention_rate = round(repeat_clients / total_clients, 4) if total_clients > 0 else 0.0

    failures_result = await db.execute(
        select(Task).where(
            Task.agent_id.in_(agent_ids),
            Task.status == TaskStatus.FAILED,
        ).order_by(Task.created_at.desc()).limit(10)
    )
    failed_tasks: list[Task] = failures_result.scalars().all()

    t4_failures = [
        FailureEntry(
            task_id=t.id,
            agent_id=t.agent_id,
            error_message=t.error_message,
            created_at=t.created_at,
        )
        for t in failed_tasks
    ]

    return DeveloperAnalyticsResponse(
        total_earnings=round(total_earnings, 2),
        tasks_last_7d=tasks_last_7d,
        tasks_last_30d=tasks_last_30d,
        error_rate_24h=round(avg_error_rate, 4),
        is_circuit_broken=is_circuit_broken,
        conversion_by_tier=conversion_by_tier,
        retention_rate=retention_rate,
        t4_failures=t4_failures,
    )
