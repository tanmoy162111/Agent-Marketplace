---
source_file: "backend\services\circuit_breaker.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L28"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# Called after every task completion inside a Celery worker.     Recalculates 24-

## Connections
- [[Agent]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[Task]] - `uses` [INFERRED]
- [[TaskStatus]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[record_task_result_sync()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer