---
source_file: "backend\routers\analytics.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L70"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# Returns aggregated analytics for the authenticated developer across all their ag

## Connections
- [[Agent]] - `uses` [INFERRED]
- [[EscrowState]] - `uses` [INFERRED]
- [[Task]] - `uses` [INFERRED]
- [[TaskStatus]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[UserRole]] - `uses` [INFERRED]
- [[developer_analytics()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer