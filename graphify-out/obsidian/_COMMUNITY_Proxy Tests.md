---
type: community
cohesion: 0.12
members: 16
---

# Proxy Tests

**Cohesion:** 0.12 - loosely connected
**Members:** 16 nodes

## Members
- [[test_forward_to_agent_raises_on_non_200()]] - code - tests\test_proxy.py
- [[test_forward_to_agent_raises_on_upstream_error()]] - code - tests\test_proxy.py
- [[test_forward_to_agent_returns_json()]] - code - tests\test_proxy.py
- [[test_proxy.py]] - code - tests\test_proxy.py
- [[test_sanitise_leaves_numbers_alone()]] - code - tests\test_proxy.py
- [[test_sanitise_rejects_oversized_payload()]] - code - tests\test_proxy.py
- [[test_sanitise_removes_ignore_previous()]] - code - tests\test_proxy.py
- [[test_sanitise_removes_sql_drop()]] - code - tests\test_proxy.py
- [[test_sanitise_removes_sql_select_star()]] - code - tests\test_proxy.py
- [[test_sanitise_strips_html()]] - code - tests\test_proxy.py
- [[test_sanitise_strips_html_in_list_values()]] - code - tests\test_proxy.py
- [[test_scan_output_clean_passes()]] - code - tests\test_proxy.py
- [[test_scan_output_detects_email()]] - code - tests\test_proxy.py
- [[test_scan_output_detects_phone_number()]] - code - tests\test_proxy.py
- [[test_scan_output_detects_script_tag()]] - code - tests\test_proxy.py
- [[test_scan_output_detects_ssn()]] - code - tests\test_proxy.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Proxy_Tests
SORT file.name ASC
```
