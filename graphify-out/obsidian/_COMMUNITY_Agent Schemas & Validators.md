---
type: community
cohesion: 0.16
members: 22
---

# Agent Schemas & Validators

**Cohesion:** 0.16 - loosely connected
**Members:** 22 nodes

## Members
- [[AgentCategory]] - code - backend\models\agent.py
- [[AgentRegisterRequest]] - code - backend\schemas\agent.py
- [[AgentRegisterResponse]] - code - backend\schemas\agent.py
- [[AgentResponse]] - code - backend\schemas\agent.py
- [[BaseModel]] - code
- [[InstallConfigResponse]] - code - backend\schemas\installation.py
- [[InstallConfigUpdate]] - code - backend\schemas\installation.py
- [[InstallRequest]] - code - backend\schemas\installation.py
- [[InstallResponse]] - code - backend\schemas\installation.py
- [[PricingTier]] - code - backend\schemas\agent.py
- [[Proxy that allows monkeypatching _get_current_user in tests.]] - rationale - backend\routers\agents.py
- [[RegisterRequest]] - code - backend\schemas\auth.py
- [[SandboxResult]] - code - backend\schemas\agent.py
- [[UserResponse]] - code - backend\schemas\auth.py
- [[agent.py]] - code - backend\models\agent.py
- [[agent.py_1]] - code - backend\schemas\agent.py
- [[auth.py_1]] - code - backend\schemas\auth.py
- [[description_length()]] - code - backend\schemas\agent.py
- [[endpoint_must_be_https()]] - code - backend\schemas\agent.py
- [[installation.py]] - code - backend\schemas\installation.py
- [[name_length()]] - code - backend\schemas\agent.py
- [[pricing_not_empty()]] - code - backend\schemas\agent.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Agent_Schemas_&_Validators
SORT file.name ASC
```

## Connections to other communities
- 24 edges to [[_COMMUNITY_Admin Decision Layer]]
- 6 edges to [[_COMMUNITY_Auth & User Registration]]
- 3 edges to [[_COMMUNITY_Admin Router & AI Prompts]]
- 3 edges to [[_COMMUNITY_Agents Router]]

## Top bridge nodes
- [[agent.py]] - degree 12, connects to 4 communities
- [[Proxy that allows monkeypatching _get_current_user in tests.]] - degree 9, connects to 2 communities
- [[BaseModel]] - degree 19, connects to 1 community
- [[agent.py_1]] - degree 11, connects to 1 community
- [[AgentCategory]] - degree 8, connects to 1 community