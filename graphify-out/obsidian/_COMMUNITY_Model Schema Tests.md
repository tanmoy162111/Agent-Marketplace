---
type: community
cohesion: 0.29
members: 7
---

# Model Schema Tests

**Cohesion:** 0.29 - loosely connected
**Members:** 7 nodes

## Members
- [[test_agent_installation_tablename()]] - code - tests\test_models.py
- [[test_agent_status_values()]] - code - tests\test_models.py
- [[test_decision_type_values()]] - code - tests\test_models.py
- [[test_escrow_state_transitions_defined()]] - code - tests\test_models.py
- [[test_install_config_tablename()]] - code - tests\test_models.py
- [[test_models.py]] - code - tests\test_models.py
- [[test_user_role_values()]] - code - tests\test_models.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Model_Schema_Tests
SORT file.name ASC
```
