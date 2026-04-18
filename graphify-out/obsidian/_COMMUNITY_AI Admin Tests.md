---
type: community
cohesion: 0.27
members: 12
---

# AI Admin Tests

**Cohesion:** 0.27 - loosely connected
**Members:** 12 nodes

## Members
- [[Confidence  0.75 → decision overridden to hold regardless of AI output.]] - rationale - tests\test_ai_admin.py
- [[High-confidence approve → AdminDecision with decision=approve.]] - rationale - tests\test_ai_admin.py
- [[If Claude returns non-JSON, decision defaults to hold with confidence=0.]] - rationale - tests\test_ai_admin.py
- [[Mock an anthropic.types.Message with text content.]] - rationale - tests\test_ai_admin.py
- [[_make_agent()]] - code - tests\test_ai_admin.py
- [[_make_claude_response()]] - code - tests\test_ai_admin.py
- [[blog generator with send_email output should be flagged.]] - rationale - tests\test_ai_admin.py
- [[test_ai_admin.py]] - code - tests\test_ai_admin.py
- [[test_low_confidence_forces_hold()]] - code - tests\test_ai_admin.py
- [[test_malformed_json_falls_back_to_hold()]] - code - tests\test_ai_admin.py
- [[test_moderate_returns_admin_decision_on_approve()]] - code - tests\test_ai_admin.py
- [[test_schema_mismatch_returns_reject()]] - code - tests\test_ai_admin.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/AI_Admin_Tests
SORT file.name ASC
```

## Connections to other communities
- 5 edges to [[_COMMUNITY_Admin Decision Layer]]

## Top bridge nodes
- [[Mock an anthropic.types.Message with text content.]] - degree 2, connects to 1 community
- [[High-confidence approve → AdminDecision with decision=approve.]] - degree 2, connects to 1 community
- [[Confidence  0.75 → decision overridden to hold regardless of AI output.]] - degree 2, connects to 1 community
- [[blog generator with send_email output should be flagged.]] - degree 2, connects to 1 community
- [[If Claude returns non-JSON, decision defaults to hold with confidence=0.]] - degree 2, connects to 1 community