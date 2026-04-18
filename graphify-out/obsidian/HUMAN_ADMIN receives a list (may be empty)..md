---
source_file: "tests\test_admin_router.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L42"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# HUMAN_ADMIN receives a list (may be empty).

## Connections
- [[AdminDecision]] - `uses` [INFERRED]
- [[Agent]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[DecisionType]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[UserRole]] - `uses` [INFERRED]
- [[test_list_decisions_returns_list_for_admin()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer