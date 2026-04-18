---
source_file: "tests\test_circuit_breaker.py"
type: "rationale"
community: "Circuit Breaker Tests"
location: "L69"
tags:
  - graphify/rationale
  - graphify/EXTRACTED
  - community/Circuit_Breaker_Tests
---

# If already circuit-broken, no second SUSPENDED write or email.

## Connections
- [[AgentStatus]] - `uses` [INFERRED]
- [[test_already_broken_does_not_re_trip()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/EXTRACTED #community/Circuit_Breaker_Tests