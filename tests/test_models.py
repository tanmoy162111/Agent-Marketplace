def test_user_role_values():
    from backend.models.user import UserRole
    assert UserRole.CLIENT == "CLIENT"
    assert UserRole.DEVELOPER == "DEVELOPER"
    assert UserRole.HUMAN_ADMIN == "HUMAN_ADMIN"


def test_agent_status_values():
    from backend.models.agent import AgentStatus
    assert AgentStatus.PENDING_SANDBOX == "PENDING_SANDBOX"
    assert AgentStatus.ACTIVE == "ACTIVE"
    assert AgentStatus.SUSPENDED == "SUSPENDED"


def test_escrow_state_transitions_defined():
    from backend.models.task import EscrowState
    assert EscrowState.HELD == "HELD"
    assert EscrowState.RELEASED == "RELEASED"
    assert EscrowState.REFUNDED == "REFUNDED"


def test_decision_type_values():
    from backend.models.admin_decision import DecisionType
    assert DecisionType.APPROVE == "approve"
    assert DecisionType.HOLD == "hold"
    assert DecisionType.REJECT == "reject"


def test_agent_installation_tablename():
    from backend.models.agent_installation import AgentInstallation
    assert AgentInstallation.__tablename__ == "agent_installations"


def test_install_config_tablename():
    from backend.models.install_config import InstallConfig
    assert InstallConfig.__tablename__ == "install_configs"
