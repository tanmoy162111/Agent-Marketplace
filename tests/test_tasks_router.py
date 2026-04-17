import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock, patch
from httpx import AsyncClient, ASGITransport


def make_mock_client_user():
    from backend.models.user import User, UserRole
    user = MagicMock(spec=User)
    user.id = uuid.uuid4()
    user.email = "client@example.com"
    user.role = UserRole.CLIENT
    return user


def make_mock_active_agent():
    from backend.models.agent import Agent, AgentStatus, AgentCategory
    agent = MagicMock(spec=Agent)
    agent.id = uuid.uuid4()
    agent.status = AgentStatus.ACTIVE
    agent.endpoint_url_encrypted = "encrypted-url-placeholder"
    agent.input_schema = {"required": ["topic"], "properties": {"topic": {"type": "string"}}}
    agent.pricing = [{"tier_key": "standard", "label": "Standard", "price_usd": 8.0}]
    agent.max_latency_seconds = 30
    return agent


@pytest.mark.asyncio
async def test_submit_task_missing_auth():
    from backend.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/tasks/submit",
            json={"agent_id": str(uuid.uuid4()), "tier_key": "standard", "input_payload": {"topic": "test"}},
        )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_submit_task_agent_not_found(monkeypatch):
    from backend.main import app
    import backend.routers.tasks as tasks_module

    mock_user = make_mock_client_user()

    async def mock_get_user(authorization, db):
        return mock_user

    monkeypatch.setattr(tasks_module, "_get_current_user", mock_get_user)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with patch("backend.routers.tasks._fetch_active_agent", new=AsyncMock(return_value=None)):
            response = await client.post(
                "/tasks/submit",
                json={
                    "agent_id": str(uuid.uuid4()),
                    "tier_key": "standard",
                    "input_payload": {"topic": "test"},
                },
                headers={"Authorization": "Bearer fake-token"},
            )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_submit_task_invalid_tier(monkeypatch):
    from backend.main import app
    import backend.routers.tasks as tasks_module

    mock_user = make_mock_client_user()
    mock_agent = make_mock_active_agent()

    async def mock_get_user(authorization, db):
        return mock_user

    monkeypatch.setattr(tasks_module, "_get_current_user", mock_get_user)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with patch("backend.routers.tasks._fetch_active_agent", new=AsyncMock(return_value=mock_agent)):
            response = await client.post(
                "/tasks/submit",
                json={
                    "agent_id": str(mock_agent.id),
                    "tier_key": "nonexistent_tier",
                    "input_payload": {"topic": "test"},
                },
                headers={"Authorization": "Bearer fake-token"},
            )
    assert response.status_code == 400
    assert "tier" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_get_task_status_not_found():
    from backend.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with patch("backend.routers.tasks._get_current_user", new=AsyncMock(return_value=make_mock_client_user())):
            with patch("backend.routers.tasks._fetch_task", new=AsyncMock(return_value=None)):
                response = await client.get(
                    f"/tasks/{uuid.uuid4()}/status",
                    headers={"Authorization": "Bearer fake-token"},
                )
    assert response.status_code == 404
