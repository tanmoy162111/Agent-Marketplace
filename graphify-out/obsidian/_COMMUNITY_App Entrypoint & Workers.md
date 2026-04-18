---
type: community
cohesion: 0.20
members: 16
---

# App Entrypoint & Workers

**Cohesion:** 0.20 - loosely connected
**Members:** 16 nodes

## Members
- [[Synchronous version of run_proxy for use inside Celery tasks.     Fetches agent]] - rationale - backend\services\proxy.py
- [[_get_sync_session()]] - code - backend\workers\task_worker.py
- [[_sanitise_string()]] - code - backend\services\proxy.py
- [[_stringify()]] - code - backend\services\proxy.py
- [[celery_app.py]] - code - backend\workers\celery_app.py
- [[config.py]] - code - backend\config.py
- [[execute_task()]] - code - backend\workers\task_worker.py
- [[forward_to_agent()]] - code - backend\services\proxy.py
- [[health()]] - code - backend\main.py
- [[main.py]] - code - backend\main.py
- [[proxy.py]] - code - backend\services\proxy.py
- [[proxy_request_sync()]] - code - backend\services\proxy.py
- [[run_proxy()]] - code - backend\services\proxy.py
- [[sanitise_input()]] - code - backend\services\proxy.py
- [[scan_output()]] - code - backend\services\proxy.py
- [[task_worker.py]] - code - backend\workers\task_worker.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/App_Entrypoint_&_Workers
SORT file.name ASC
```

## Connections to other communities
- 3 edges to [[_COMMUNITY_Auth & User Registration]]
- 3 edges to [[_COMMUNITY_Admin Decision Layer]]
- 2 edges to [[_COMMUNITY_Admin Router & AI Prompts]]
- 2 edges to [[_COMMUNITY_Agents Router]]
- 1 edge to [[_COMMUNITY_Settings & Celery Config]]

## Top bridge nodes
- [[config.py]] - degree 9, connects to 4 communities
- [[task_worker.py]] - degree 8, connects to 3 communities
- [[execute_task()]] - degree 3, connects to 1 community
- [[Synchronous version of run_proxy for use inside Celery tasks.     Fetches agent]] - degree 2, connects to 1 community