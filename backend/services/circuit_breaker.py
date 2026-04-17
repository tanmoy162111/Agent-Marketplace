from __future__ import annotations

import uuid
from datetime import datetime, timezone, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.agent import Agent, AgentStatus
from ..models.task import Task, TaskStatus
from ..models.user import User


CIRCUIT_BREAKER_THRESHOLD = 0.10
MIN_TASKS_FOR_TRIP = 5


def send_circuit_breaker_alert(developer_email: str, agent_name: str, error_rate: float) -> None:
    from ..services.email import send_circuit_breaker_email
    send_circuit_breaker_email(
        developer_email=developer_email,
        agent_name=agent_name,
        error_rate=error_rate,
    )


def record_task_result_sync(agent_id: uuid.UUID, success: bool, db: Session) -> None:
    """
    Called after every task completion inside a Celery worker.
    Recalculates 24-hour error rate and trips the circuit breaker if threshold exceeded.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)

    recent_tasks = db.execute(
        select(Task).where(
            Task.agent_id == agent_id,
            Task.created_at >= cutoff,
        )
    ).scalars().all()

    total = len(recent_tasks)
    if total < MIN_TASKS_FOR_TRIP:
        error_rate = 0.0 if total == 0 else (
            sum(1 for t in recent_tasks if t.status == TaskStatus.FAILED) / total
        )
        agent = db.execute(select(Agent).where(Agent.id == agent_id)).scalar_one()
        agent.error_rate_24h = round(error_rate, 4)
        db.commit()
        return

    failed = sum(1 for t in recent_tasks if t.status == TaskStatus.FAILED)
    error_rate = round(failed / total, 4)

    agent = db.execute(select(Agent).where(Agent.id == agent_id)).scalar_one()
    agent.error_rate_24h = error_rate

    if error_rate > CIRCUIT_BREAKER_THRESHOLD and not agent.is_circuit_broken:
        agent.is_circuit_broken = True
        agent.status = AgentStatus.SUSPENDED
        db.commit()

        developer = db.execute(
            select(User).where(User.id == agent.developer_id)
        ).scalar_one()
        send_circuit_breaker_alert(
            developer_email=developer.email,
            agent_name=agent.name,
            error_rate=error_rate,
        )
    else:
        db.commit()


def reset_circuit_breaker_sync(agent_id: uuid.UUID, db: Session) -> None:
    """Reset is_circuit_broken, set status back to ACTIVE, clear error_rate_24h."""
    agent = db.execute(select(Agent).where(Agent.id == agent_id)).scalar_one()
    agent.is_circuit_broken = False
    agent.status = AgentStatus.ACTIVE
    agent.error_rate_24h = 0.0
    db.commit()


# ── Async variants for FastAPI route use ─────────────────────────────────────

async def record_task_result(agent_id: uuid.UUID, success: bool, db) -> None:
    import asyncio
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, lambda: record_task_result_sync(agent_id, success, db.sync_session))


async def reset_circuit_breaker(agent_id: uuid.UUID, db) -> None:
    import asyncio
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, lambda: reset_circuit_breaker_sync(agent_id, db.sync_session))
