---
type: community
cohesion: 0.13
members: 26
---

# Auth & User Registration

**Cohesion:** 0.13 - loosely connected
**Members:** 26 nodes

## Members
- [[_fetch_active_agent()]] - code - backend\routers\installations.py
- [[_fetch_active_agent()_1]] - code - backend\routers\tasks.py
- [[_fetch_installation()]] - code - backend\routers\installations.py
- [[_fetch_task()]] - code - backend\routers\tasks.py
- [[_get_current_user()_3]] - code - backend\routers\installations.py
- [[_get_current_user()_4]] - code - backend\routers\tasks.py
- [[_list_installations()]] - code - backend\routers\installations.py
- [[agent_installation.py]] - code - backend\models\agent_installation.py
- [[auth.py]] - code - backend\routers\auth.py
- [[auth.py_2]] - code - backend\services\auth.py
- [[database.py]] - code - backend\database.py
- [[get_db()]] - code - backend\database.py
- [[get_me()]] - code - backend\routers\auth.py
- [[get_task_status()]] - code - backend\routers\tasks.py
- [[install_agent()]] - code - backend\routers\installations.py
- [[install_config.py]] - code - backend\models\install_config.py
- [[installations.py]] - code - backend\routers\installations.py
- [[is_disposable_email()]] - code - backend\services\auth.py
- [[register()]] - code - backend\routers\auth.py
- [[review.py]] - code - backend\models\review.py
- [[submit_task()]] - code - backend\routers\tasks.py
- [[tasks.py]] - code - backend\routers\tasks.py
- [[uninstall_agent()]] - code - backend\routers\installations.py
- [[update_config()]] - code - backend\routers\installations.py
- [[user.py]] - code - backend\models\user.py
- [[verify_supabase_token()]] - code - backend\services\auth.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Auth_&_User_Registration
SORT file.name ASC
```

## Connections to other communities
- 12 edges to [[_COMMUNITY_Admin Decision Layer]]
- 6 edges to [[_COMMUNITY_Agent Schemas & Validators]]
- 5 edges to [[_COMMUNITY_Admin Router & AI Prompts]]
- 3 edges to [[_COMMUNITY_App Entrypoint & Workers]]
- 3 edges to [[_COMMUNITY_Agents Router]]

## Top bridge nodes
- [[database.py]] - degree 16, connects to 5 communities
- [[user.py]] - degree 11, connects to 4 communities
- [[auth.py_2]] - degree 9, connects to 4 communities
- [[tasks.py]] - degree 12, connects to 3 communities
- [[installations.py]] - degree 14, connects to 1 community