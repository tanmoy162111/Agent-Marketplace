---
type: community
cohesion: 0.27
members: 10
---

# Sandbox Build Tests

**Cohesion:** 0.27 - loosely connected
**Members:** 10 nodes

## Members
- [[make_agent()]] - code - tests\test_sandbox.py
- [[test_build_happy_path_payload_includes_optional()]] - code - tests\test_sandbox.py
- [[test_build_happy_path_payload_includes_required()]] - code - tests\test_sandbox.py
- [[test_build_max_payload_uses_max_for_integers()]] - code - tests\test_sandbox.py
- [[test_build_min_payload_required_only()]] - code - tests\test_sandbox.py
- [[test_inject_special_chars_into_strings()]] - code - tests\test_sandbox.py
- [[test_run_sandbox_all_pass()]] - code - tests\test_sandbox.py
- [[test_run_sandbox_returns_latency()]] - code - tests\test_sandbox.py
- [[test_run_sandbox_t2_fail_on_500()]] - code - tests\test_sandbox.py
- [[test_sandbox.py]] - code - tests\test_sandbox.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Sandbox_Build_Tests
SORT file.name ASC
```
