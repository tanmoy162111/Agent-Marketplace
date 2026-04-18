from __future__ import annotations

from uuid import UUID, uuid4

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.admin_decision import AdminDecision, DecisionType
from ..models.task import EscrowState, Task, TaskStatus


async def open_dispute(
    task_id: UUID,
    client_id: UUID,
    reason: str,
    db: AsyncSession,
) -> None:
    """
    Client marks a completed task as failed.
    Places escrow on HELD and records an AdminDecision HOLD for audit trail.
    """
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.client_id != client_id:
        raise HTTPException(status_code=403, detail="Not your task")
    if task.status != TaskStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Can only dispute completed tasks")

    task.escrow_state = EscrowState.HELD

    decision = AdminDecision(
        id=uuid4(),
        agent_id=task.agent_id,
        decision=DecisionType.HOLD,
        confidence=1.0,
        reasoning=f"Client dispute (task {task_id}): {reason}",
        made_by_ai=False,
    )
    db.add(decision)
    await db.commit()


async def resolve_dispute(
    task_id: UUID,
    upheld: bool,
    db: AsyncSession,
) -> None:
    """
    Admin resolves a dispute.
    upheld=True → refund client (REFUNDED, task FAILED).
    upheld=False → release to developer (RELEASED).
    """
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    if upheld:
        task.escrow_state = EscrowState.REFUNDED
        task.status = TaskStatus.FAILED
    else:
        task.escrow_state = EscrowState.RELEASED

    await db.commit()
