---
type: community
cohesion: 0.22
members: 9
---

# Analytics & Admin Tests

**Cohesion:** 0.22 - loosely connected
**Members:** 9 nodes

## Members
- [[admin_user()]] - code - tests\test_admin_router.py
- [[client_user()]] - code - tests\test_admin_router.py
- [[developer_user()]] - code - tests\test_admin_router.py
- [[test_admin_router.py]] - code - tests\test_admin_router.py
- [[test_analytics_requires_developer_role()]] - code - tests\test_admin_router.py
- [[test_analytics_returns_expected_keys()]] - code - tests\test_admin_router.py
- [[test_list_decisions_requires_human_admin()]] - code - tests\test_admin_router.py
- [[test_list_decisions_returns_list_for_admin()]] - code - tests\test_admin_router.py
- [[test_override_approve_sets_agent_active()]] - code - tests\test_admin_router.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Analytics_&_Admin_Tests
SORT file.name ASC
```

## Connections to other communities
- 5 edges to [[_COMMUNITY_Admin Decision Layer]]

## Top bridge nodes
- [[test_analytics_requires_developer_role()]] - degree 2, connects to 1 community
- [[test_analytics_returns_expected_keys()]] - degree 2, connects to 1 community
- [[test_list_decisions_requires_human_admin()]] - degree 2, connects to 1 community
- [[test_list_decisions_returns_list_for_admin()]] - degree 2, connects to 1 community
- [[test_override_approve_sets_agent_active()]] - degree 2, connects to 1 community