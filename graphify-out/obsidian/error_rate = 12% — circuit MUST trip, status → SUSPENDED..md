---
source_file: "tests\test_circuit_breaker.py"
type: "rationale"
community: "Circuit Breaker Tests"
location: "L36"
tags:
  - graphify/rationale
  - graphify/EXTRACTED
  - community/Circuit_Breaker_Tests
---

# error_rate = 12% — circuit MUST trip, status → SUSPENDED.

## Connections
- [[AgentStatus]] - `uses` [INFERRED]
- [[test_trips_when_error_rate_exceeds_threshold()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/EXTRACTED #community/Circuit_Breaker_Tests