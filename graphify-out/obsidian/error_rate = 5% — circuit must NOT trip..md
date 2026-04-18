---
source_file: "tests\test_circuit_breaker.py"
type: "rationale"
community: "Circuit Breaker Tests"
location: "L18"
tags:
  - graphify/rationale
  - graphify/EXTRACTED
  - community/Circuit_Breaker_Tests
---

# error_rate = 5% — circuit must NOT trip.

## Connections
- [[AgentStatus]] - `uses` [INFERRED]
- [[test_no_trip_when_error_rate_below_threshold()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/EXTRACTED #community/Circuit_Breaker_Tests