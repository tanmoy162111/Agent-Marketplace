from ..models.task import EscrowState

VALID_TRANSITIONS: dict[EscrowState, set[EscrowState]] = {
    EscrowState.HELD: {EscrowState.RELEASED, EscrowState.REFUNDED},
    EscrowState.RELEASED: set(),
    EscrowState.REFUNDED: set(),
}


def transition(current: EscrowState, next_state: EscrowState) -> EscrowState:
    if next_state not in VALID_TRANSITIONS[current]:
        raise ValueError(
            f"Invalid escrow transition: {current.value} → {next_state.value}"
        )
    return next_state
