import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from httpx import AsyncClient, ASGITransport


@pytest.fixture
def client_user():
    user = MagicMock()
    user.id = uuid4()
    user.role = "CLIENT"
    return user


@pytest.mark.asyncio
async def test_create_stack_returns_201(client_user):
    from backend.main import app

    mock_stack = MagicMock()
    mock_stack.id = uuid4()
    mock_stack.name = "My Stack"
    mock_stack.description = "Test"
    mock_stack.created_at = MagicMock()
    mock_stack.created_at.isoformat.return_value = "2026-04-17T00:00:00Z"
    mock_stack.updated_at = MagicMock()
    mock_stack.updated_at.isoformat.return_value = "2026-04-17T00:00:00Z"

    with (
        patch("backend.routers.stacks.get_current_user", return_value=client_user),
        patch("backend.routers.stacks.get_db") as mock_db_dep,
    ):
        db = AsyncMock()
        db.add = MagicMock()
        db.commit = AsyncMock()
        db.refresh = AsyncMock(side_effect=lambda obj: setattr(obj, "id", mock_stack.id))
        mock_db_dep.return_value.__aenter__ = AsyncMock(return_value=db)
        mock_db_dep.return_value.__aexit__ = AsyncMock(return_value=False)

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.post(
                "/stacks",
                json={"name": "My Stack", "description": "Test"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert resp.status_code == 201


@pytest.mark.asyncio
async def test_list_stacks_returns_200(client_user):
    from backend.main import app

    with (
        patch("backend.routers.stacks.get_current_user", return_value=client_user),
        patch("backend.routers.stacks.get_db") as mock_db_dep,
    ):
        db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db.execute = AsyncMock(return_value=mock_result)
        mock_db_dep.return_value.__aenter__ = AsyncMock(return_value=db)
        mock_db_dep.return_value.__aexit__ = AsyncMock(return_value=False)

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.get("/stacks", headers={"Authorization": "Bearer fake-token"})
        assert resp.status_code == 200
        assert resp.json() == []


@pytest.mark.asyncio
async def test_run_stack_returns_task_outputs(client_user):
    from backend.main import app

    stack_id = uuid4()

    mock_item = MagicMock()
    mock_item.agent_id = uuid4()
    mock_item.tier_key = "standard"
    mock_item.input_mapping = {}
    mock_item.position = 1

    mock_stack = MagicMock()
    mock_stack.client_id = client_user.id
    mock_stack.items = [mock_item]

    proxy_result = {"output": "result from agent", "status": "completed"}

    with (
        patch("backend.routers.stacks.get_current_user", return_value=client_user),
        patch("backend.routers.stacks.get_db") as mock_db_dep,
        patch("backend.routers.stacks.run_proxy", new_callable=AsyncMock, return_value=proxy_result),
    ):
        db = AsyncMock()
        db.get = AsyncMock(return_value=mock_stack)
        mock_db_dep.return_value.__aenter__ = AsyncMock(return_value=db)
        mock_db_dep.return_value.__aexit__ = AsyncMock(return_value=False)

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.post(
                f"/stacks/{stack_id}/run",
                json={"initial_input": {"query": "hello"}},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert "results" in data
        assert len(data["results"]) == 1
