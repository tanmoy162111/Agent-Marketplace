---
source_file: "tests\test_ai_admin.py"
type: "rationale"
community: "AI Admin Tests"
location: "L97"
tags:
  - graphify/rationale
  - graphify/EXTRACTED
  - community/AI_Admin_Tests
---

# If Claude returns non-JSON, decision defaults to hold with confidence=0.

## Connections
- [[DecisionType]] - `uses` [INFERRED]
- [[test_malformed_json_falls_back_to_hold()]] - `rationale_for` [EXTRACTED]

#graphify/rationale #graphify/EXTRACTED #community/AI_Admin_Tests