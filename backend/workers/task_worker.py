from __future__ import annotations

import uuid
from datetime import datetime, timezone

from celery import Task
from celery.utils.log import get_task_logger
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from ..config import settings
from ..models.task import Task as TaskModel, TaskStatus, EscrowState
from ..services.proxy import proxy_request_sync
from ..services.circuit_breaker import record_task_result_sync
from .celery_app import celery_app

logger = get_task_logger(__name__)

_sync_engine = None
_SyncSession: sessionmaker | None = None


def _get_sync_session() -> Session:
    global _sync_engine, _SyncSession
    if _sync_engine is None:
        sync_url = settings.database_url.replace(
            "postgresql+asyncpg://", "postgresql+psycopg2://"
        )
        _sync_engine = create_engine(sync_url, pool_pre_ping=True)
        _SyncSession = sessionmaker(bind=_sync_engine, expire_on_commit=False)
    return _SyncSession()


@celery_app.task(bind=True, max_retries=2, default_retry_delay=5, name="backend.workers.task_worker.execute_task")
def execute_task(self: Task, task_id: str) -> dict:
    """
    Execute an agent task via the proxy service.

    Steps:
      1. Open a sync DB session.
      2. Fetch the Task row.
      3. Call proxy (sync wrapper around the existing proxy service).
      4. On success: status=completed, escrow=RELEASED, completed_at=now().
      5. On failure: status=failed, escrow=REFUNDED, error_message=str(e).
      6. Record result for circuit breaker.
    """
    db: Session = _get_sync_session()
    try:
        task_row = db.execute(
            select(TaskModel).where(TaskModel.id == uuid.UUID(task_id))
        ).scalar_one_or_none()

        if task_row is None:
            logger.error("Task %s not found in DB", task_id)
            return {"status": "not_found", "task_id": task_id}

        try:
            output = proxy_request_sync(
                agent_id=task_row.agent_id,
                payload=task_row.input_payload,
                db=db,
            )
            task_row.status = TaskStatus.COMPLETED
            task_row.escrow_state = EscrowState.RELEASED
            task_row.output_payload = output
            task_row.completed_at = datetime.now(timezone.utc)
            db.commit()
            record_task_result_sync(agent_id=task_row.agent_id, success=True, db=db)
            return {"status": "completed", "task_id": task_id}

        except Exception as exc:
            db.rollback()
            task_row = db.execute(
                select(TaskModel).where(TaskModel.id == uuid.UUID(task_id))
            ).scalar_one()
            task_row.status = TaskStatus.FAILED
            task_row.escrow_state = EscrowState.REFUNDED
            task_row.error_message = str(exc)[:1000]
            task_row.completed_at = datetime.now(timezone.utc)
            db.commit()
            record_task_result_sync(agent_id=task_row.agent_id, success=False, db=db)

            if self.request.retries < self.max_retries:
                raise self.retry(exc=exc)

            return {"status": "failed", "task_id": task_id, "error": str(exc)}

    finally:
        db.close()
