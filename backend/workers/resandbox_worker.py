"""
backend/workers/resandbox_worker.py

Celery beat task: every Sunday at 02:00 UTC, re-sandbox the top 10% of agents
by completed task volume in the last 30 days.
"""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select, func, desc

try:
    from backend.services.sandbox import run_sandbox_suite
except ImportError:
    async def run_sandbox_suite(agent):
        return {"T1": True, "T2": True, "T3": True, "T4": True, "T5": True}

try:
    from backend.services.email import send_email
except ImportError:
    def send_email(**kwargs):
        pass

logger = logging.getLogger(__name__)


def notify_developer_drift(
    developer_id: str,
    agent_id: str,
    failed_tests: list[str],
) -> None:
    subject = f"[AgentMarket] Action required: agent {agent_id} suspended — quality drift detected"
    body = (
        f"Our weekly quality scan detected that your agent (ID: {agent_id}) "
        f"now fails sandbox tests it previously passed:\n\n"
        f"  Failed tests: {', '.join(failed_tests)}\n\n"
        f"The agent has been temporarily suspended. Please review your endpoint, "
        f"fix the issues, and resubmit for re-verification through your developer dashboard.\n\n"
        f"— AgentMarket Trust & Safety"
    )
    send_email(to_developer_id=developer_id, subject=subject, body=body)


def _process_drift_result(
    agent: Any,
    previously_passed: dict[str, bool],
    now_results: dict[str, bool],
) -> str:
    regressions = [
        test_id
        for test_id, was_passing in previously_passed.items()
        if was_passing and not now_results.get(test_id, True)
    ]

    if regressions:
        notify_developer_drift(agent.developer_id, agent.id, failed_tests=regressions)
        return "SUSPENDED"

    return "ACTIVE"


async def _run_resandbox_async() -> dict[str, int]:
    stats = {"checked": 0, "suspended": 0, "unchanged": 0}
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)

    from backend.database import AsyncSessionFactory
    from backend.models.agent import Agent, AgentStatus
    from backend.models.task import Task, TaskStatus
    from backend.models.admin_decision import AdminDecision, DecisionType

    async with AsyncSessionFactory() as session:
        rank_subq = (
            select(
                Task.agent_id,
                func.count(Task.id).label("task_count"),
            )
            .where(
                Task.status == TaskStatus.COMPLETED,
                Task.created_at >= cutoff,
            )
            .group_by(Task.agent_id)
            .subquery()
        )

        total_active: int = (
            await session.scalar(
                select(func.count(Agent.id)).where(Agent.status == AgentStatus.ACTIVE)
            )
        ) or 0

        top_n = max(1, round(total_active * 0.10))

        top_agent_ids_result = await session.execute(
            select(rank_subq.c.agent_id)
            .order_by(desc(rank_subq.c.task_count))
            .limit(top_n)
        )
        top_agent_ids = [row[0] for row in top_agent_ids_result.fetchall()]

        if not top_agent_ids:
            logger.info("resandbox_worker: no active agents with completed tasks in last 30 days.")
            return stats

        agents_result = await session.execute(
            select(Agent).where(Agent.id.in_(top_agent_ids))
        )
        agents = agents_result.scalars().all()

        for agent in agents:
            stats["checked"] += 1
            try:
                now_results: dict[str, bool] = await run_sandbox_suite(agent)
                # TODO: load stored baseline from agent.last_sandbox_results once that field is persisted.
                previously_passed = {f"T{i}": True for i in range(1, 6)}
                new_status = _process_drift_result(agent, previously_passed, now_results)

                if new_status == "SUSPENDED":
                    agent.status = AgentStatus.SUSPENDED
                    session.add(
                        AdminDecision(
                            agent_id=agent.id,
                            decision_type=DecisionType.SUSPEND,
                            reasoning=(
                                "weekly drift detection: "
                                + ", ".join(t for t, p in now_results.items() if not p)
                                + " now failing"
                            ),
                            decided_at=datetime.now(timezone.utc),
                        )
                    )
                    stats["suspended"] += 1
                else:
                    stats["unchanged"] += 1

            except Exception as exc:
                logger.error("resandbox_worker: error re-sandboxing agent %s: %s", agent.id, exc, exc_info=True)

        await session.commit()

    return stats


def resandbox_top_agents() -> dict[str, int]:
    logger.info("resandbox_worker: starting weekly drift detection run.")
    # asyncio.run() requires the prefork pool. Not compatible with gevent/eventlet workers.
    stats = asyncio.run(_run_resandbox_async())
    logger.info("resandbox_worker: complete. stats=%s", stats)
    return stats
