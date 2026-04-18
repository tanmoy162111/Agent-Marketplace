---
type: community
cohesion: 0.50
members: 4
---

# Auth Schema Tests

**Cohesion:** 0.50 - moderately connected
**Members:** 4 nodes

## Members
- [[test_auth_schemas.py]] - code - tests\test_auth_schemas.py
- [[test_register_request_invalid_role()]] - code - tests\test_auth_schemas.py
- [[test_register_request_valid()]] - code - tests\test_auth_schemas.py
- [[test_user_response_from_dict()]] - code - tests\test_auth_schemas.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Auth_Schema_Tests
SORT file.name ASC
```
