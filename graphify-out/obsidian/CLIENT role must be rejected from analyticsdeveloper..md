---
source_file: "tests\test_admin_router.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L143"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# CLIENT role must be rejected from /analytics/developer.

## Connections
- [[AdminDecision]] - `uses` [INFERRED]
- [[Agent]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[DecisionType]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[UserRole]] - `uses` [INFERRED]
- [[test_analytics_requires_developer_role()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer