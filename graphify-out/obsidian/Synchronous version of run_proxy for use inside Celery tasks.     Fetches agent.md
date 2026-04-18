---
source_file: "backend\services\proxy.py"
type: "rationale"
community: "App Entrypoint & Workers"
location: "L106"
tags:
  - graphify/rationale
  - graphify/EXTRACTED
  - community/App_Entrypoint_&_Workers
---

# Synchronous version of run_proxy for use inside Celery tasks.     Fetches agent

## Connections
- [[Agent]] - `uses` [INFERRED]
- [[proxy_request_sync()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/EXTRACTED #community/App_Entrypoint_&_Workers