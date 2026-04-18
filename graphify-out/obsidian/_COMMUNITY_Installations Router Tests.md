---
type: community
cohesion: 0.48
members: 7
---

# Installations Router Tests

**Cohesion:** 0.48 - moderately connected
**Members:** 7 nodes

## Members
- [[make_mock_client_user()]] - code - tests\test_installations_router.py
- [[test_install_agent_not_found()]] - code - tests\test_installations_router.py
- [[test_install_missing_auth()]] - code - tests\test_installations_router.py
- [[test_installations_router.py]] - code - tests\test_installations_router.py
- [[test_list_installations_returns_200()]] - code - tests\test_installations_router.py
- [[test_uninstall_not_found()]] - code - tests\test_installations_router.py
- [[test_update_config_not_found()]] - code - tests\test_installations_router.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Installations_Router_Tests
SORT file.name ASC
```
