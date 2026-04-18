---
source_file: "tests\test_admin_router.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L71"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# POST /admin/decisions/{id}/override with approve sets agent.status=ACTIVE.

## Connections
- [[AdminDecision]] - `uses` [INFERRED]
- [[Agent]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[DecisionType]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[UserRole]] - `uses` [INFERRED]
- [[test_override_approve_sets_agent_active()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer