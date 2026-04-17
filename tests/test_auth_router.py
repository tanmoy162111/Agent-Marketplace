import pytest
from httpx import AsyncClient, ASGITransport
from datetime import datetime, timezone


@pytest.mark.asyncio
async def test_register_disposable_email_rejected(monkeypatch):
    from backend.main import app
    import backend.routers.auth as auth_module

    async def mock_verify(token: str):
        return {"sub": "uid-123", "email": "hacker@mailinator.com"}

    monkeypatch.setattr(auth_module, "verify_supabase_token", mock_verify)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/auth/register",
            json={"role": "CLIENT", "tos_accepted_at": datetime.now(timezone.utc).isoformat()},
            headers={"Authorization": "Bearer fake-token"},
        )
    assert response.status_code == 400
    assert "Disposable email" in response.json()["detail"]


@pytest.mark.asyncio
async def test_register_missing_auth_header():
    from backend.main import app

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/auth/register",
            json={"role": "CLIENT", "tos_accepted_at": datetime.now(timezone.utc).isoformat()},
        )
    assert response.status_code == 422
