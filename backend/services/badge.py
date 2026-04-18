from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.agent import Agent
from ..models.review import Review
from ..models.task import Task, TaskStatus


async def compute_badge_eligibility(agent_id: UUID, db: AsyncSession) -> bool:
    """Return True if agent meets Verified badge criteria."""
    completed = await db.scalar(
        select(func.count()).where(
            Task.agent_id == agent_id,
            Task.status == TaskStatus.COMPLETED,
        )
    )
    avg_rating = await db.scalar(
        select(func.avg(Review.rating)).where(Review.agent_id == agent_id)
    )
    agent = await db.get(Agent, agent_id)
    if agent is None:
        return False
    return (
        completed is not None
        and completed >= 10
        and avg_rating is not None
        and float(avg_rating) >= 4.5
        and agent.error_rate_24h < 0.05
    )


async def award_badge(agent_id: UUID, db: AsyncSession) -> None:
    """Mark agent as AgentMarket Verified."""
    agent = await db.get(Agent, agent_id)
    if agent is None:
        return
    agent.is_verified = True
    agent.verified_at = datetime.now(timezone.utc)
    await db.commit()


async def revoke_badge(agent_id: UUID, db: AsyncSession) -> None:
    """Remove AgentMarket Verified status."""
    agent = await db.get(Agent, agent_id)
    if agent is None:
        return
    agent.is_verified = False
    await db.commit()
