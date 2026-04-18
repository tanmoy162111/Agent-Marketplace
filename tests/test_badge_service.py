import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4


@pytest.mark.asyncio
async def test_compute_badge_eligibility_returns_true_when_criteria_met():
    """10+ completed tasks, avg rating >= 4.5, error_rate < 0.05 → True."""
    from backend.services.badge import compute_badge_eligibility

    agent_id = uuid4()
    db = AsyncMock()

    # scalar calls: first returns completed count, second returns avg_rating
    db.scalar = AsyncMock(side_effect=[10, 4.7])

    mock_agent = MagicMock()
    mock_agent.error_rate_24h = 0.02
    db.get = AsyncMock(return_value=mock_agent)

    result = await compute_badge_eligibility(agent_id, db)
    assert result is True


@pytest.mark.asyncio
async def test_compute_badge_eligibility_returns_false_low_rating():
    from backend.services.badge import compute_badge_eligibility

    agent_id = uuid4()
    db = AsyncMock()
    db.scalar = AsyncMock(side_effect=[15, 3.9])

    mock_agent = MagicMock()
    mock_agent.error_rate_24h = 0.01
    db.get = AsyncMock(return_value=mock_agent)

    result = await compute_badge_eligibility(agent_id, db)
    assert result is False


@pytest.mark.asyncio
async def test_compute_badge_eligibility_returns_false_high_error_rate():
    from backend.services.badge import compute_badge_eligibility

    agent_id = uuid4()
    db = AsyncMock()
    db.scalar = AsyncMock(side_effect=[20, 4.9])

    mock_agent = MagicMock()
    mock_agent.error_rate_24h = 0.10
    db.get = AsyncMock(return_value=mock_agent)

    result = await compute_badge_eligibility(agent_id, db)
    assert result is False


@pytest.mark.asyncio
async def test_award_badge_sets_is_verified():
    from backend.services.badge import award_badge

    agent_id = uuid4()
    db = AsyncMock()
    mock_agent = MagicMock()
    mock_agent.is_verified = False
    db.get = AsyncMock(return_value=mock_agent)

    await award_badge(agent_id, db)

    assert mock_agent.is_verified is True
    assert mock_agent.verified_at is not None
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_revoke_badge_clears_is_verified():
    from backend.services.badge import revoke_badge

    agent_id = uuid4()
    db = AsyncMock()
    mock_agent = MagicMock()
    mock_agent.is_verified = True
    db.get = AsyncMock(return_value=mock_agent)

    await revoke_badge(agent_id, db)

    assert mock_agent.is_verified is False
    db.commit.assert_awaited_once()
