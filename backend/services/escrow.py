from ..models.task import EscrowState

VALID_TRANSITIONS: dict[EscrowState, set[EscrowState]] = {
    EscrowState.HELD: {EscrowState.RELEASED, EscrowState.REFUNDED},
    EscrowState.RELEASED: set(),
    EscrowState.REFUNDED: set(),
}


def transition(current: EscrowState, next_state: EscrowState) -> EscrowState:
    allowed = VALID_TRANSITIONS.get(current)
    if allowed is None or next_state not in allowed:
        raise ValueError(
            f"Invalid escrow transition: {current.value} → {next_state.value}"
        )
    return next_state
