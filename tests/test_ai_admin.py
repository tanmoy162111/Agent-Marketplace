import uuid
from unittest.mock import MagicMock, patch
import pytest


def _make_agent(name="TestBot", description="Does things", category="other",
                input_keys=None, output_keys=None):
    agent = MagicMock()
    agent.id = uuid.uuid4()
    agent.name = name
    agent.description = description
    agent.category = category
    agent.input_schema = {"properties": {k: {} for k in (input_keys or ["topic"])}}
    agent.output_schema = {"properties": {k: {} for k in (output_keys or ["result"])}}
    return agent


def _make_claude_response(decision="approve", confidence=0.95, reasoning="Looks fine", flags=None):
    """Mock an anthropic.types.Message with text content."""
    import json
    content_block = MagicMock()
    content_block.text = json.dumps({
        "decision": decision,
        "confidence": confidence,
        "reasoning": reasoning,
        "flags": flags or [],
    })
    message = MagicMock()
    message.content = [content_block]
    return message


def test_moderate_returns_admin_decision_on_approve():
    """High-confidence approve → AdminDecision with decision=approve."""
    from backend.services.ai_admin import moderate_agent_listing
    from backend.models.admin_decision import DecisionType

    agent = _make_agent()
    db = MagicMock()

    with patch("backend.services.ai_admin.client") as mock_client:
        mock_client.messages.create.return_value = _make_claude_response(
            decision="approve", confidence=0.92
        )
        decision = moderate_agent_listing(agent=agent, db=db)

    assert decision.decision == DecisionType.APPROVE
    assert decision.confidence == 0.92
    assert decision.made_by_ai is True
    db.add.assert_called_once_with(decision)
    db.commit.assert_called_once()


def test_low_confidence_forces_hold():
    """Confidence < 0.75 → decision overridden to hold regardless of AI output."""
    from backend.services.ai_admin import moderate_agent_listing
    from backend.models.admin_decision import DecisionType

    agent = _make_agent()
    db = MagicMock()

    with patch("backend.services.ai_admin.client") as mock_client:
        mock_client.messages.create.return_value = _make_claude_response(
            decision="approve", confidence=0.60
        )
        decision = moderate_agent_listing(agent=agent, db=db)

    assert decision.decision == DecisionType.HOLD
    assert decision.confidence == 0.60


def test_schema_mismatch_returns_reject():
    """blog generator with send_email output should be flagged."""
    from backend.services.ai_admin import moderate_agent_listing
    from backend.models.admin_decision import DecisionType

    agent = _make_agent(
        name="BlogForge",
        description="Writes SEO blog posts",
        output_keys=["send_email", "email_list"],
    )
    db = MagicMock()

    with patch("backend.services.ai_admin.client") as mock_client:
        mock_client.messages.create.return_value = _make_claude_response(
            decision="reject",
            confidence=0.91,
            flags=["schema_description_mismatch"],
        )
        decision = moderate_agent_listing(agent=agent, db=db)

    assert decision.decision == DecisionType.REJECT
    assert "schema_description_mismatch" in decision.flags


def test_malformed_json_falls_back_to_hold():
    """If Claude returns non-JSON, decision defaults to hold with confidence=0."""
    from backend.services.ai_admin import moderate_agent_listing
    from backend.models.admin_decision import DecisionType

    agent = _make_agent()
    db = MagicMock()

    bad_content = MagicMock()
    bad_content.text = "Sorry, I cannot assist with that."
    bad_message = MagicMock()
    bad_message.content = [bad_content]

    with patch("backend.services.ai_admin.client") as mock_client:
        mock_client.messages.create.return_value = bad_message
        decision = moderate_agent_listing(agent=agent, db=db)

    assert decision.decision == DecisionType.HOLD
    assert decision.confidence == 0.0
    assert "parse_error" in decision.flags
