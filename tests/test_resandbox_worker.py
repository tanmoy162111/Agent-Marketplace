"""
Tests for the weekly re-sandbox Celery beat task.
Run: pytest tests/test_resandbox_worker.py -v
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch, call
from datetime import datetime, timedelta


@pytest.fixture
def mock_db_session():
    session = AsyncMock()
    return session


@pytest.fixture
def top_agents():
    """Simulate three agents in the top 10% by completed task count."""
    agents = []
    for i in range(3):
        a = MagicMock()
        a.id = f"agent-{i:03d}"
        a.status = "ACTIVE"
        a.developer_id = f"dev-{i:03d}"
        a.developer_email = f"dev{i}@example.com"
        agents.append(a)
    return agents


def test_resandbox_top_agents_suspends_drifted_agent(top_agents, mock_db_session):
    """
    When an agent that previously passed all sandbox tests now fails one,
    its status must be set to SUSPENDED and the developer notified.
    """
    from backend.workers.resandbox_worker import _process_drift_result

    agent = top_agents[0]
    previously_passed = {"T1": True, "T2": True, "T3": True, "T4": True, "T5": True}
    now_results = {"T1": True, "T2": False, "T3": True, "T4": True, "T5": True}  # T2 regressed

    with patch("backend.workers.resandbox_worker.notify_developer_drift") as mock_notify:
        action = _process_drift_result(agent, previously_passed, now_results)

    assert action == "SUSPENDED"
    mock_notify.assert_called_once_with(agent.developer_id, agent.id, failed_tests=["T2"])


def test_resandbox_top_agents_keeps_passing_agent(top_agents):
    """
    When an agent still passes all sandbox tests its status must remain ACTIVE.
    """
    from backend.workers.resandbox_worker import _process_drift_result

    agent = top_agents[1]
    previously_passed = {"T1": True, "T2": True, "T3": True, "T4": True, "T5": True}
    now_results = {"T1": True, "T2": True, "T3": True, "T4": True, "T5": True}

    with patch("backend.workers.resandbox_worker.notify_developer_drift") as mock_notify:
        action = _process_drift_result(agent, previously_passed, now_results)

    assert action == "ACTIVE"
    mock_notify.assert_not_called()
