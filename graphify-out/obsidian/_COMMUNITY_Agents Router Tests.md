---
type: community
cohesion: 0.40
members: 6
---

# Agents Router Tests

**Cohesion:** 0.40 - moderately connected
**Members:** 6 nodes

## Members
- [[make_mock_user()]] - code - tests\test_agents_router.py
- [[test_agents_router.py]] - code - tests\test_agents_router.py
- [[test_list_agents_returns_200()]] - code - tests\test_agents_router.py
- [[test_register_agent_missing_auth()]] - code - tests\test_agents_router.py
- [[test_register_agent_non_developer_rejected()]] - code - tests\test_agents_router.py
- [[test_register_agent_non_https_rejected()]] - code - tests\test_agents_router.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Agents_Router_Tests
SORT file.name ASC
```
