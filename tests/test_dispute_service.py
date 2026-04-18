import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4


@pytest.mark.asyncio
async def test_open_dispute_holds_escrow():
    """open_dispute sets escrow_state to HELD and adds AdminDecision."""
    from backend.services.dispute import open_dispute
    from backend.models.task import TaskStatus, EscrowState

    task_id = uuid4()
    client_id = uuid4()

    mock_task = MagicMock()
    mock_task.client_id = client_id
    mock_task.status = TaskStatus.COMPLETED
    mock_task.agent_id = uuid4()

    db = AsyncMock()
    db.get = AsyncMock(return_value=mock_task)
    db.add = MagicMock()
    db.commit = AsyncMock()

    await open_dispute(task_id, client_id, "Agent did not deliver", db)

    assert mock_task.escrow_state == EscrowState.HELD
    db.add.assert_called_once()
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_open_dispute_raises_403_if_not_owner():
    """Client cannot dispute another client's task."""
    from backend.services.dispute import open_dispute
    from backend.models.task import TaskStatus
    from fastapi import HTTPException

    task_id = uuid4()
    client_id = uuid4()
    other_client_id = uuid4()

    mock_task = MagicMock()
    mock_task.client_id = other_client_id
    mock_task.status = TaskStatus.COMPLETED

    db = AsyncMock()
    db.get = AsyncMock(return_value=mock_task)

    with pytest.raises(HTTPException) as exc_info:
        await open_dispute(task_id, client_id, "reason", db)
    assert exc_info.value.status_code == 403


@pytest.mark.asyncio
async def test_open_dispute_raises_400_if_not_completed():
    """Can only dispute completed tasks."""
    from backend.services.dispute import open_dispute
    from backend.models.task import TaskStatus
    from fastapi import HTTPException

    task_id = uuid4()
    client_id = uuid4()

    mock_task = MagicMock()
    mock_task.client_id = client_id
    mock_task.status = TaskStatus.FAILED  # not completed

    db = AsyncMock()
    db.get = AsyncMock(return_value=mock_task)

    with pytest.raises(HTTPException) as exc_info:
        await open_dispute(task_id, client_id, "reason", db)
    assert exc_info.value.status_code == 400


@pytest.mark.asyncio
async def test_resolve_dispute_upheld_refunds_and_marks_failed():
    """Upholding dispute: escrow → REFUNDED, task → FAILED."""
    from backend.services.dispute import resolve_dispute
    from backend.models.task import TaskStatus, EscrowState

    task_id = uuid4()
    mock_task = MagicMock()

    db = AsyncMock()
    db.get = AsyncMock(return_value=mock_task)
    db.commit = AsyncMock()

    await resolve_dispute(task_id, upheld=True, db=db)

    assert mock_task.escrow_state == EscrowState.REFUNDED
    assert mock_task.status == TaskStatus.FAILED
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_resolve_dispute_rejected_releases_escrow():
    """Rejecting dispute: escrow → RELEASED, task status unchanged."""
    from backend.services.dispute import resolve_dispute
    from backend.models.task import EscrowState

    task_id = uuid4()
    mock_task = MagicMock()

    db = AsyncMock()
    db.get = AsyncMock(return_value=mock_task)
    db.commit = AsyncMock()

    await resolve_dispute(task_id, upheld=False, db=db)

    assert mock_task.escrow_state == EscrowState.RELEASED
    db.commit.assert_awaited_once()
