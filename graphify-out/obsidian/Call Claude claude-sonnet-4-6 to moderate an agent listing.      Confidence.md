---
source_file: "backend\services\ai_admin.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L42"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# Call Claude claude-sonnet-4-6 to moderate an agent listing.      Confidence <

## Connections
- [[AdminDecision]] - `uses` [INFERRED]
- [[Agent]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[DecisionType]] - `uses` [INFERRED]
- [[moderate_agent_listing()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer