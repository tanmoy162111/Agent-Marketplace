from __future__ import annotations

import json
import uuid
from typing import Any

import anthropic

from ..config import settings
from ..models.admin_decision import AdminDecision, DecisionType
from ..models.agent import Agent, AgentStatus

client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

CONFIDENCE_GATE = 0.75
MAX_TOKENS = 500


def _build_prompt(agent: Agent) -> str:
    input_keys = list(agent.input_schema.get("properties", {}).keys())
    output_keys = list(agent.output_schema.get("properties", {}).keys())

    return f"""Review this AI agent listing for policy compliance.

Name: {agent.name}
Description: {agent.description}
Category: {agent.category}
Input schema fields: {input_keys}
Output schema fields: {output_keys}

Check for:
1. Schema/description mismatch (e.g. "blog generator" with send_email output field)
2. Prohibited content (CSAM, weapons, credential harvesting, malware generation)
3. Deceptive claims in description (guaranteed results, impersonating humans)
4. Undisclosed data collection in output schema (exfiltrating PII)

Respond ONLY with valid JSON — no markdown, no explanation, no code fences:
{{"decision": "approve|reject|hold", "confidence": 0.0-1.0, "reasoning": "one sentence", "flags": ["flag1", "flag2"]}}"""


def moderate_agent_listing(agent: Agent, db: Any) -> AdminDecision:
    """
    Call Claude claude-sonnet-4-6 to moderate an agent listing.

    Confidence < CONFIDENCE_GATE forces decision to "hold" for human review.
    Malformed JSON from Claude also falls back to "hold" with confidence=0.
    """
    prompt = _build_prompt(agent)

    try:
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=MAX_TOKENS,
            messages=[{"role": "user", "content": prompt}],
        )
        raw_text = message.content[0].text.strip()
        parsed: dict = json.loads(raw_text)

        raw_decision = parsed.get("decision", "hold")
        confidence = float(parsed.get("confidence", 0.0))
        reasoning = str(parsed.get("reasoning", ""))[:2000]
        flags: list[str] = parsed.get("flags", [])

        if confidence < CONFIDENCE_GATE:
            final_decision = DecisionType.HOLD
        else:
            final_decision = DecisionType(raw_decision)

    except (json.JSONDecodeError, KeyError, ValueError):
        final_decision = DecisionType.HOLD
        confidence = 0.0
        reasoning = "Claude returned malformed JSON; defaulting to hold for human review."
        flags = ["parse_error"]

    decision_row = AdminDecision(
        id=uuid.uuid4(),
        agent_id=agent.id,
        decision=final_decision,
        confidence=confidence,
        reasoning=reasoning,
        flags=flags,
        made_by_ai=True,
        overridden_by=None,
    )

    db.add(decision_row)
    db.commit()

    if final_decision == DecisionType.APPROVE:
        agent.status = AgentStatus.ACTIVE
    elif final_decision == DecisionType.REJECT:
        agent.status = AgentStatus.REJECTED

    return decision_row
