---
source_file: "backend\services\circuit_breaker.py"
type: "rationale"
community: "Admin Decision Layer"
location: "L75"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Admin_Decision_Layer
---

# Reset is_circuit_broken, set status back to ACTIVE, clear error_rate_24h.

## Connections
- [[Agent]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[Task]] - `uses` [INFERRED]
- [[TaskStatus]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[reset_circuit_breaker_sync()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Admin_Decision_Layer