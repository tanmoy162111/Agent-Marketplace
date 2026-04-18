---
source_file: "tests\test_celery_app.py"
type: "rationale"
community: "Settings & Celery Config"
location: "L14"
tags:
  - graphify/rationale
  - graphify/EXTRACTED
  - community/Settings_&_Celery_Config
---

# Celery broker must equal settings.redis_url.

## Connections
- [[Settings]] - `uses` [INFERRED]
- [[test_celery_app_broker_matches_redis_url()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/EXTRACTED #community/Settings_&_Celery_Config