---
source_file: "backend\routers\agents.py"
type: "rationale"
community: "Agent Schemas & Validators"
location: "L50"
tags:
  - graphify/rationale
  - graphify/INFERRED
  - community/Agent_Schemas_&_Validators
---

# Proxy that allows monkeypatching _get_current_user in tests.

## Connections
- [[Agent]] - `uses` [INFERRED]
- [[AgentRegisterRequest]] - `uses` [INFERRED]
- [[AgentRegisterResponse]] - `uses` [INFERRED]
- [[AgentResponse]] - `uses` [INFERRED]
- [[AgentStatus]] - `uses` [INFERRED]
- [[SandboxResult]] - `uses` [INFERRED]
- [[User]] - `uses` [INFERRED]
- [[UserRole]] - `uses` [INFERRED]
- [[_current_user_proxy()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/INFERRED #community/Agent_Schemas_&_Validators