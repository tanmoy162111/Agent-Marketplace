---
type: community
cohesion: 0.18
members: 16
---

# Admin Router & AI Prompts

**Cohesion:** 0.18 - loosely connected
**Members:** 16 nodes

## Members
- [[_build_prompt()]] - code - backend\services\ai_admin.py
- [[_get_current_user()]] - code - backend\routers\admin.py
- [[_get_db()]] - code - backend\routers\admin.py
- [[admin.py]] - code - backend\routers\admin.py
- [[admin_decision.py]] - code - backend\models\admin_decision.py
- [[ai_admin.py]] - code - backend\services\ai_admin.py
- [[circuit_breaker.py]] - code - backend\services\circuit_breaker.py
- [[get_decision()]] - code - backend\routers\admin.py
- [[list_decisions()]] - code - backend\routers\admin.py
- [[moderate_agent_listing()]] - code - backend\services\ai_admin.py
- [[override_decision()]] - code - backend\routers\admin.py
- [[record_task_result()]] - code - backend\services\circuit_breaker.py
- [[record_task_result_sync()]] - code - backend\services\circuit_breaker.py
- [[reset_circuit_breaker()]] - code - backend\services\circuit_breaker.py
- [[reset_circuit_breaker_sync()]] - code - backend\services\circuit_breaker.py
- [[send_circuit_breaker_alert()]] - code - backend\services\circuit_breaker.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Admin_Router_&_AI_Prompts
SORT file.name ASC
```

## Connections to other communities
- 9 edges to [[_COMMUNITY_Admin Decision Layer]]
- 5 edges to [[_COMMUNITY_Auth & User Registration]]
- 3 edges to [[_COMMUNITY_Agent Schemas & Validators]]
- 2 edges to [[_COMMUNITY_App Entrypoint & Workers]]

## Top bridge nodes
- [[circuit_breaker.py]] - degree 10, connects to 4 communities
- [[admin.py]] - degree 13, connects to 3 communities
- [[admin_decision.py]] - degree 5, connects to 2 communities
- [[ai_admin.py]] - degree 5, connects to 2 communities
- [[record_task_result_sync()]] - degree 4, connects to 1 community