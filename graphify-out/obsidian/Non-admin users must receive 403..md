---
source_file: "tests\test_admin_router.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L28"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# Non-admin users must receive 403.

## Connections
- [[AdminDecision]] - `uses` [INFERRED]
- [[Agent]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[DecisionType]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[UserRole]] - `uses` [INFERRED]
- [[test_list_decisions_requires_human_admin()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer