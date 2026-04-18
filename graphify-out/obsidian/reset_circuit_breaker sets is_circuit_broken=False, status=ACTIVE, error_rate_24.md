---
source_file: "tests\test_circuit_breaker.py"
type: "rationale"
community: "Circuit Breaker Tests"
location: "L88"
tags:
  - graphify/rationale
  - graphify/EXTRACTED
  - community/Circuit_Breaker_Tests
---

# reset_circuit_breaker sets is_circuit_broken=False, status=ACTIVE, error_rate_24

## Connections
- [[AgentStatus]] - `uses` [INFERRED]
- [[test_reset_clears_circuit_breaker()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/EXTRACTED #community/Circuit_Breaker_Tests