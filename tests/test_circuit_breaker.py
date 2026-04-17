import uuid
from unittest.mock import MagicMock, patch
import pytest


def _make_sync_db(tasks_rows, agent):
    """Build a minimal mock sync Session."""
    db = MagicMock()
    task_result = MagicMock()
    task_result.scalars.return_value.all.return_value = tasks_rows
    agent_result = MagicMock()
    agent_result.scalar_one.return_value = agent
    db.execute.side_effect = [task_result, agent_result]
    return db


def test_no_trip_when_error_rate_below_threshold():
    """error_rate = 5% — circuit must NOT trip."""
    from backend.services.circuit_breaker import record_task_result_sync
    from backend.models.agent import AgentStatus

    agent = MagicMock()
    agent.is_circuit_broken = False
    agent.status = AgentStatus.ACTIVE

    tasks = [MagicMock(status="failed")] * 1 + [MagicMock(status="completed")] * 19
    db = _make_sync_db(tasks, agent)

    record_task_result_sync(agent_id=uuid.uuid4(), success=True, db=db)

    assert agent.is_circuit_broken is False
    assert agent.status == AgentStatus.ACTIVE


def test_trips_when_error_rate_exceeds_threshold():
    """error_rate = 12% — circuit MUST trip, status → SUSPENDED."""
    from backend.services.circuit_breaker import record_task_result_sync
    from backend.models.agent import AgentStatus

    agent = MagicMock()
    agent.is_circuit_broken = False
    agent.status = AgentStatus.ACTIVE
    agent.id = uuid.uuid4()
    agent.developer_id = uuid.uuid4()

    developer = MagicMock()
    developer.email = "dev@example.com"

    tasks = [MagicMock(status="failed")] * 3 + [MagicMock(status="completed")] * 22

    db = MagicMock()
    task_result = MagicMock()
    task_result.scalars.return_value.all.return_value = tasks
    agent_result = MagicMock()
    agent_result.scalar_one.return_value = agent
    dev_result = MagicMock()
    dev_result.scalar_one.return_value = developer
    db.execute.side_effect = [task_result, agent_result, dev_result]

    with patch("backend.services.circuit_breaker.send_circuit_breaker_alert") as mock_alert:
        record_task_result_sync(agent_id=agent.id, success=False, db=db)

    assert agent.is_circuit_broken is True
    assert agent.status == AgentStatus.SUSPENDED
    mock_alert.assert_called_once()


def test_already_broken_does_not_re_trip():
    """If already circuit-broken, no second SUSPENDED write or email."""
    from backend.services.circuit_breaker import record_task_result_sync
    from backend.models.agent import AgentStatus

    agent = MagicMock()
    agent.is_circuit_broken = True
    agent.status = AgentStatus.SUSPENDED

    tasks = [MagicMock(status="failed")] * 5 + [MagicMock(status="completed")] * 10
    db = _make_sync_db(tasks, agent)

    with patch("backend.services.circuit_breaker.send_circuit_breaker_alert") as mock_alert:
        record_task_result_sync(agent_id=uuid.uuid4(), success=False, db=db)

    assert agent.status == AgentStatus.SUSPENDED
    mock_alert.assert_not_called()


def test_reset_clears_circuit_breaker():
    """reset_circuit_breaker sets is_circuit_broken=False, status=ACTIVE, error_rate_24h=0."""
    from backend.services.circuit_breaker import reset_circuit_breaker_sync
    from backend.models.agent import AgentStatus

    agent = MagicMock()
    agent.is_circuit_broken = True
    agent.status = AgentStatus.SUSPENDED
    agent.error_rate_24h = 0.15

    agent_result = MagicMock()
    agent_result.scalar_one.return_value = agent
    db = MagicMock()
    db.execute.return_value = agent_result

    reset_circuit_breaker_sync(agent_id=uuid.uuid4(), db=db)

    assert agent.is_circuit_broken is False
    assert agent.status == AgentStatus.ACTIVE
    assert agent.error_rate_24h == 0.0
    db.commit.assert_called_once()
