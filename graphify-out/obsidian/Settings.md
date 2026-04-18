---
source_file: "backend\config.py"
type: "code"
community: "Settings & Celery Config"
location: "L4"
tags:
  - graphify/code
  - graphify/INFERRED
  - community/Settings_&_Celery_Config
---

# Settings

## Connections
- [[BaseSettings]] - `inherits` [EXTRACTED]
- [[Celery broker must equal settings.redis_url.]] - `uses` [INFERRED]
- [[Task must accept task_id as its sole argument.]] - `uses` [INFERRED]
- [[config.py]] - `contains` [EXTRACTED]
- [[execute_task must be importable and registered with Celery.]] - `uses` [INFERRED]

#graphify/code #graphify/INFERRED #community/Settings_&_Celery_Config