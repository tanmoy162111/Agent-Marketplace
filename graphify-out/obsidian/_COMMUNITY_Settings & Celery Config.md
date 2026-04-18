---
type: community
cohesion: 0.22
members: 11
---

# Settings & Celery Config

**Cohesion:** 0.22 - loosely connected
**Members:** 11 nodes

## Members
- [[BaseSettings]] - code
- [[Celery broker must equal settings.redis_url.]] - rationale - tests\test_celery_app.py
- [[Settings]] - code - backend\config.py
- [[Task must accept task_id as its sole argument.]] - rationale - tests\test_celery_app.py
- [[execute_task must be importable and registered with Celery.]] - rationale - tests\test_celery_app.py
- [[test_celery_app.py]] - code - tests\test_celery_app.py
- [[test_celery_app_broker_matches_redis_url()]] - code - tests\test_celery_app.py
- [[test_execute_task_is_registered()]] - code - tests\test_celery_app.py
- [[test_execute_task_signature()]] - code - tests\test_celery_app.py
- [[test_settings_has_anthropic_api_key()]] - code - tests\test_celery_app.py
- [[test_settings_has_redis_url()]] - code - tests\test_celery_app.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Settings_&_Celery_Config
SORT file.name ASC
```

## Connections to other communities
- 1 edge to [[_COMMUNITY_App Entrypoint & Workers]]

## Top bridge nodes
- [[Settings]] - degree 5, connects to 1 community