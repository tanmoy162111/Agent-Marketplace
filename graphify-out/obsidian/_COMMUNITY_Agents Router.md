---
type: community
cohesion: 0.14
members: 18
---

# Agents Router

**Cohesion:** 0.14 - loosely connected
**Members:** 18 nodes

## Members
- [[Decrypt a previously encrypted endpoint URL.]] - rationale - backend\services\encryption.py
- [[Encrypt a developer endpoint URL using Fernet symmetric encryption.]] - rationale - backend\services\encryption.py
- [[Notify a developer their agent has been auto-suspended. No-ops if RESEND_API_KEY]] - rationale - backend\services\email.py
- [[Send a sandbox failure report email. No-ops if RESEND_API_KEY is not set.]] - rationale - backend\services\email.py
- [[_current_user_proxy()]] - code - backend\routers\agents.py
- [[_format_failure_report()]] - code - backend\services\email.py
- [[_get_current_user()_1]] - code - backend\routers\agents.py
- [[agents.py]] - code - backend\routers\agents.py
- [[decrypt_url()]] - code - backend\services\encryption.py
- [[email.py]] - code - backend\services\email.py
- [[encrypt_url()]] - code - backend\services\encryption.py
- [[encryption.py]] - code - backend\services\encryption.py
- [[get_agent()]] - code - backend\routers\agents.py
- [[list_active_agents()]] - code - backend\routers\agents.py
- [[list_agents()]] - code - backend\routers\agents.py
- [[register_agent()]] - code - backend\routers\agents.py
- [[send_circuit_breaker_email()]] - code - backend\services\email.py
- [[send_sandbox_failure_report()]] - code - backend\services\email.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Agents_Router
SORT file.name ASC
```

## Connections to other communities
- 3 edges to [[_COMMUNITY_Auth & User Registration]]
- 3 edges to [[_COMMUNITY_Agent Schemas & Validators]]
- 2 edges to [[_COMMUNITY_App Entrypoint & Workers]]
- 1 edge to [[_COMMUNITY_Sandbox Tests]]

## Top bridge nodes
- [[agents.py]] - degree 14, connects to 3 communities
- [[email.py]] - degree 5, connects to 1 community
- [[encryption.py]] - degree 4, connects to 1 community
- [[_current_user_proxy()]] - degree 3, connects to 1 community