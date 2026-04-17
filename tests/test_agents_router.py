import pytest
import uuid
from unittest.mock import AsyncMock, patch, MagicMock
from httpx import AsyncClient, ASGITransport

REGISTER_PAYLOAD = {
    "name": "BlogForge",
    "description": "SEO-optimised blog post generator, produces full drafts with headings.",
    "category": "content_seo",
    "endpoint_url": "https://api.example.com/run",
    "api_key": "secret-api-key",
    "input_schema": {
        "required": ["topic"],
        "properties": {"topic": {"type": "string"}},
    },
    "output_schema": {
        "required": ["content"],
        "properties": {"content": {"type": "string"}},
    },
    "pricing": [{"tier_key": "standard", "label": "Standard", "price_usd": 8.0}],
}


def make_mock_user(role="DEVELOPER"):
    from backend.models.user import User, UserRole
    user = MagicMock(spec=User)
    user.id = uuid.uuid4()
    user.email = "dev@example.com"
    user.role = UserRole.DEVELOPER if role == "DEVELOPER" else UserRole.CLIENT
    return user


async def test_register_agent_non_developer_rejected(monkeypatch):
    from backend.main import app
    import backend.routers.agents as agents_module

    mock_user = make_mock_user(role="CLIENT")

    async def mock_get_current_user(authorization, db):
        return mock_user

    monkeypatch.setattr(agents_module, "_get_current_user", mock_get_current_user)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/agents/register",
            json=REGISTER_PAYLOAD,
            headers={"Authorization": "Bearer fake-token"},
        )
    assert response.status_code == 403


async def test_register_agent_non_https_rejected():
    from backend.main import app

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        bad_payload = {**REGISTER_PAYLOAD, "endpoint_url": "http://insecure.example.com/run"}
        response = await client.post(
            "/agents/register",
            json=bad_payload,
            headers={"Authorization": "Bearer fake-token"},
        )
    assert response.status_code == 422


async def test_register_agent_missing_auth():
    from backend.main import app

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/agents/register", json=REGISTER_PAYLOAD)
    assert response.status_code == 422


async def test_list_agents_returns_200():
    from backend.main import app

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with patch("backend.routers.agents.list_active_agents", new=AsyncMock(return_value=[])):
            response = await client.get("/agents")
    assert response.status_code == 200
    assert response.json() == []
