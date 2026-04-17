import pytest
from backend.models.task import EscrowState


def test_held_to_released():
    from backend.services.escrow import transition
    result = transition(EscrowState.HELD, EscrowState.RELEASED)
    assert result == EscrowState.RELEASED


def test_held_to_refunded():
    from backend.services.escrow import transition
    result = transition(EscrowState.HELD, EscrowState.REFUNDED)
    assert result == EscrowState.REFUNDED


def test_released_is_terminal():
    from backend.services.escrow import transition
    with pytest.raises(ValueError, match="Invalid escrow transition"):
        transition(EscrowState.RELEASED, EscrowState.REFUNDED)


def test_refunded_is_terminal():
    from backend.services.escrow import transition
    with pytest.raises(ValueError, match="Invalid escrow transition"):
        transition(EscrowState.REFUNDED, EscrowState.RELEASED)


def test_held_to_held_invalid():
    from backend.services.escrow import transition
    with pytest.raises(ValueError, match="Invalid escrow transition"):
        transition(EscrowState.HELD, EscrowState.HELD)


def test_released_to_released_invalid():
    from backend.services.escrow import transition
    with pytest.raises(ValueError, match="Invalid escrow transition"):
        transition(EscrowState.RELEASED, EscrowState.RELEASED)


def test_refunded_to_refunded_invalid():
    from backend.services.escrow import transition
    with pytest.raises(ValueError, match="Invalid escrow transition"):
        transition(EscrowState.REFUNDED, EscrowState.REFUNDED)
