import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock, patch
from httpx import AsyncClient, ASGITransport


@pytest.fixture
def admin_user():
    from backend.models.user import User, UserRole
    u = MagicMock(spec=User)
    u.id = uuid.uuid4()
    u.role = UserRole.HUMAN_ADMIN
    u.email = "admin@agentmarket.dev"
    return u


@pytest.fixture
def client_user():
    from backend.models.user import User, UserRole
    u = MagicMock(spec=User)
    u.id = uuid.uuid4()
    u.role = UserRole.CLIENT
    return u


@pytest.mark.asyncio
async def test_list_decisions_requires_human_admin(client_user, monkeypatch):
    """Non-admin users must receive 403."""
    from backend.main import app
    import backend.routers.admin as admin_mod

    monkeypatch.setattr(admin_mod, "_get_current_user", AsyncMock(return_value=client_user))

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/admin/decisions", headers={"Authorization": "Bearer tok"})

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_list_decisions_returns_list_for_admin(admin_user, monkeypatch):
    """HUMAN_ADMIN receives a list (may be empty)."""
    from backend.main import app
    from backend.database import get_db
    import backend.routers.admin as admin_mod
    from sqlalchemy.ext.asyncio import AsyncSession

    monkeypatch.setattr(admin_mod, "_get_current_user", AsyncMock(return_value=admin_user))

    mock_db = AsyncMock(spec=AsyncSession)
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_db.execute = AsyncMock(return_value=mock_result)

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            response = await ac.get("/admin/decisions", headers={"Authorization": "Bearer tok"})
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_override_approve_sets_agent_active(admin_user, monkeypatch):
    """POST /admin/decisions/{id}/override with approve sets agent.status=ACTIVE."""
    from backend.main import app
    from backend.database import get_db
    import backend.routers.admin as admin_mod
    from backend.models.admin_decision import DecisionType, AdminDecision
    from backend.models.agent import AgentStatus, Agent
    from sqlalchemy.ext.asyncio import AsyncSession

    monkeypatch.setattr(admin_mod, "_get_current_user", AsyncMock(return_value=admin_user))

    decision_id = uuid.uuid4()
    agent_id = uuid.uuid4()

    mock_decision = MagicMock(spec=AdminDecision)
    mock_decision.id = decision_id
    mock_decision.agent_id = agent_id
    mock_decision.decision = DecisionType.HOLD
    mock_decision.made_by_ai = True

    mock_agent = MagicMock(spec=Agent)
    mock_agent.id = agent_id
    mock_agent.status = AgentStatus.SUSPENDED
    mock_agent.is_circuit_broken = True

    mock_db = AsyncMock(spec=AsyncSession)
    call_count = 0

    async def side_effect_execute(stmt, *a, **kw):
        nonlocal call_count
        call_count += 1
        result = MagicMock()
        if call_count == 1:
            result.scalar_one_or_none.return_value = mock_decision
        else:
            result.scalar_one_or_none.return_value = mock_agent
        return result

    mock_db.execute = side_effect_execute

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with patch("backend.routers.admin.reset_circuit_breaker_sync") as mock_reset:
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
                response = await ac.post(
                    f"/admin/decisions/{decision_id}/override",
                    json={"decision": "approve", "reasoning": "Manually reviewed, looks fine"},
                    headers={"Authorization": "Bearer tok"},
                )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    assert mock_agent.status == AgentStatus.ACTIVE
    mock_reset.assert_called_once()


# ── Analytics endpoint tests ──────────────────────────────────────────────────

@pytest.fixture
def developer_user():
    from backend.models.user import User, UserRole
    u = MagicMock(spec=User)
    u.id = uuid.uuid4()
    u.role = UserRole.DEVELOPER
    return u


@pytest.mark.asyncio
async def test_analytics_requires_developer_role(client_user, monkeypatch):
    """CLIENT role must be rejected from /analytics/developer."""
    from backend.main import app
    import backend.routers.analytics as analytics_mod

    monkeypatch.setattr(analytics_mod, "_get_current_user", AsyncMock(return_value=client_user))

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/analytics/developer", headers={"Authorization": "Bearer tok"})

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_analytics_returns_expected_keys(developer_user, monkeypatch):
    """Response must include all documented metric keys."""
    from backend.main import app
    from backend.database import get_db
    import backend.routers.analytics as analytics_mod
    from sqlalchemy.ext.asyncio import AsyncSession

    monkeypatch.setattr(analytics_mod, "_get_current_user", AsyncMock(return_value=developer_user))

    mock_db = AsyncMock(spec=AsyncSession)
    empty_result = MagicMock()
    empty_result.scalars.return_value.all.return_value = []
    empty_result.scalar.return_value = 0
    empty_result.scalar_one_or_none.return_value = None
    empty_result.all.return_value = []
    mock_db.execute = AsyncMock(return_value=empty_result)

    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            response = await ac.get("/analytics/developer", headers={"Authorization": "Bearer tok"})
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200
    data = response.json()
    required_keys = {
        "total_earnings",
        "tasks_last_7d",
        "tasks_last_30d",
        "error_rate_24h",
        "is_circuit_broken",
        "conversion_by_tier",
        "retention_rate",
        "t4_failures",
    }
    assert required_keys.issubset(data.keys()), f"Missing keys: {required_keys - data.keys()}"
