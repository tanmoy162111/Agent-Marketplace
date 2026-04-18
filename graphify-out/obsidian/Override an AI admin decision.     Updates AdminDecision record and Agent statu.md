---
source_file: "backend\routers\admin.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L111"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# Override an AI admin decision.     Updates AdminDecision record and Agent statu

## Connections
- [[AdminDecision]] - `uses` [INFERRED]
- [[Agent]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[DecisionType]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[UserRole]] - `uses` [INFERRED]
- [[override_decision()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer