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


@pytest.mark.asyncio
async def test_install_missing_auth():
    from backend.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/installations",
            json={"agent_id": str(uuid.uuid4())},
        )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_install_agent_not_found(monkeypatch):
    from backend.main import app
    import backend.routers.installations as inst_module

    mock_user = make_mock_client_user()

    async def mock_get_user(authorization, db):
        return mock_user

    monkeypatch.setattr(inst_module, "_get_current_user", mock_get_user)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with patch("backend.routers.installations._fetch_active_agent", new=AsyncMock(return_value=None)):
            response = await client.post(
                "/installations",
                json={"agent_id": str(uuid.uuid4())},
                headers={"Authorization": "Bearer fake-token"},
            )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_installations_returns_200(monkeypatch):
    from backend.main import app
    import backend.routers.installations as inst_module

    mock_user = make_mock_client_user()

    async def mock_get_user(authorization, db):
        return mock_user

    monkeypatch.setattr(inst_module, "_get_current_user", mock_get_user)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with patch("backend.routers.installations._list_installations", new=AsyncMock(return_value=[])):
            response = await client.get(
                "/installations",
                headers={"Authorization": "Bearer fake-token"},
            )
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_uninstall_not_found(monkeypatch):
    from backend.main import app
    import backend.routers.installations as inst_module

    mock_user = make_mock_client_user()

    async def mock_get_user(authorization, db):
        return mock_user

    monkeypatch.setattr(inst_module, "_get_current_user", mock_get_user)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with patch("backend.routers.installations._fetch_installation", new=AsyncMock(return_value=None)):
            response = await client.delete(
                f"/installations/{uuid.uuid4()}",
                headers={"Authorization": "Bearer fake-token"},
            )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_config_not_found(monkeypatch):
    from backend.main import app
    import backend.routers.installations as inst_module

    mock_user = make_mock_client_user()

    async def mock_get_user(authorization, db):
        return mock_user

    monkeypatch.setattr(inst_module, "_get_current_user", mock_get_user)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with patch("backend.routers.installations._fetch_installation", new=AsyncMock(return_value=None)):
            response = await client.put(
                f"/installations/{uuid.uuid4()}/config",
                json={"defaults": {}, "preferred_tier_key": "standard"},
                headers={"Authorization": "Bearer fake-token"},
            )
    assert response.status_code == 404
