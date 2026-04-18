---
source_file: "backend\models\admin_decision.py"
type: "code"
community: "Admin Decision Layer"
location: "L12"
tags:
  - graphify/code
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# DecisionType

## Connections
- [[AdminDecisionResponse]] - `uses` [INFERRED]
- [[Base]] - `uses` [INFERRED]
- [[CLIENT role must be rejected from analyticsdeveloper.]] - `uses` [INFERRED]
- [[Call Claude claude-sonnet-4-6 to moderate an agent listing.      Confidence]] - `uses` [INFERRED]
- [[Confidence  0.75 → decision overridden to hold regardless of AI output.]] - `uses` [INFERRED]
- [[HUMAN_ADMIN receives a list (may be empty).]] - `uses` [INFERRED]
- [[High-confidence approve → AdminDecision with decision=approve.]] - `uses` [INFERRED]
- [[If Claude returns non-JSON, decision defaults to hold with confidence=0.]] - `uses` [INFERRED]
- [[Mock an anthropic.types.Message with text content.]] - `uses` [INFERRED]
- [[Non-admin users must receive 403.]] - `uses` [INFERRED]
- [[Override an AI admin decision.     Updates AdminDecision record and Agent statu]] - `uses` [INFERRED]
- [[OverrideRequest]] - `uses` [INFERRED]
- [[POST admindecisions{id}override with approve sets agent.status=ACTIVE.]] - `uses` [INFERRED]
- [[Response must include all documented metric keys.]] - `uses` [INFERRED]
- [[admin_decision.py]] - `contains` [EXTRACTED]
- [[blog generator with send_email output should be flagged.]] - `uses` [INFERRED]
- [[str]] - `inherits` [EXTRACTED]

#graphify/code #graphify/INFERRED #community/Admin_Decision_Layer