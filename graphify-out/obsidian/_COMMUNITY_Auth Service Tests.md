---
type: community
cohesion: 0.33
members: 6
---

# Auth Service Tests

**Cohesion:** 0.33 - loosely connected
**Members:** 6 nodes

## Members
- [[test_auth_service.py]] - code - tests\test_auth_service.py
- [[test_disposable_email_blocked()]] - code - tests\test_auth_service.py
- [[test_disposable_email_case_insensitive()]] - code - tests\test_auth_service.py
- [[test_disposable_email_tempmail()]] - code - tests\test_auth_service.py
- [[test_legitimate_email_allowed()]] - code - tests\test_auth_service.py
- [[test_verify_token_invalid_raises_401()]] - code - tests\test_auth_service.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Auth_Service_Tests
SORT file.name ASC
```
