import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from httpx import AsyncClient, ASGITransport


@pytest.fixture
def client_user():
    user = MagicMock()
    user.id = uuid4()
    user.role = "CLIENT"
    user.email = "client@example.com"
    return user


@pytest.mark.asyncio
async def test_post_review_returns_201_for_valid_request(client_user):
    """Client with a completed task and no existing review gets 201."""
    from backend.main import app

    task_id = uuid4()
    agent_id = uuid4()

    mock_task = MagicMock()
    mock_task.client_id = client_user.id
    mock_task.agent_id = agent_id
    mock_task.status = "completed"

    async def fake_get(model, pk):
        if str(model.__tablename__) == "tasks":
            return mock_task
        return None

    with (
        patch("backend.routers.reviews.get_current_user", return_value=client_user),
        patch("backend.routers.reviews.get_db") as mock_db_dep,
        patch("backend.routers.reviews.compute_badge_eligibility", new_callable=AsyncMock, return_value=False),
    ):
        db = AsyncMock()
        db.get = AsyncMock(side_effect=lambda m, pk: mock_task if hasattr(m, "__tablename__") else None)
        db.scalar = AsyncMock(return_value=None)  # no existing review
        db.add = MagicMock()
        db.commit = AsyncMock()
        db.refresh = AsyncMock()
        mock_db_dep.return_value.__aenter__ = AsyncMock(return_value=db)
        mock_db_dep.return_value.__aexit__ = AsyncMock(return_value=False)

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.post(
                "/reviews",
                json={"task_id": str(task_id), "rating": 5, "comment": "Excellent!"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert resp.status_code == 201


@pytest.mark.asyncio
async def test_post_review_returns_409_for_duplicate(client_user):
    """Second review for the same task returns 409."""
    from backend.main import app

    task_id = uuid4()
    agent_id = uuid4()

    mock_task = MagicMock()
    mock_task.client_id = client_user.id
    mock_task.agent_id = agent_id
    mock_task.status = "completed"

    mock_existing_review = MagicMock()

    with (
        patch("backend.routers.reviews.get_current_user", return_value=client_user),
        patch("backend.routers.reviews.get_db") as mock_db_dep,
    ):
        db = AsyncMock()
        db.get = AsyncMock(return_value=mock_task)
        db.scalar = AsyncMock(return_value=mock_existing_review)
        mock_db_dep.return_value.__aenter__ = AsyncMock(return_value=db)
        mock_db_dep.return_value.__aexit__ = AsyncMock(return_value=False)

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.post(
                "/reviews",
                json={"task_id": str(task_id), "rating": 4, "comment": "Good"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert resp.status_code == 409


@pytest.mark.asyncio
async def test_get_reviews_returns_list():
    """Public endpoint returns list of reviews newest-first."""
    from backend.main import app

    agent_id = uuid4()

    mock_review = MagicMock()
    mock_review.rating = 5
    mock_review.comment = "Great agent!"
    mock_review.created_at = "2026-04-17T00:00:00Z"

    with patch("backend.routers.reviews.get_db") as mock_db_dep:
        db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_review]
        db.execute = AsyncMock(return_value=mock_result)
        mock_db_dep.return_value.__aenter__ = AsyncMock(return_value=db)
        mock_db_dep.return_value.__aexit__ = AsyncMock(return_value=False)

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.get(f"/agents/{agent_id}/reviews")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
