---
type: community
cohesion: 0.25
members: 8
---

# Escrow State Tests

**Cohesion:** 0.25 - loosely connected
**Members:** 8 nodes

## Members
- [[test_escrow.py]] - code - tests\test_escrow.py
- [[test_held_to_held_invalid()]] - code - tests\test_escrow.py
- [[test_held_to_refunded()]] - code - tests\test_escrow.py
- [[test_held_to_released()]] - code - tests\test_escrow.py
- [[test_refunded_is_terminal()]] - code - tests\test_escrow.py
- [[test_refunded_to_refunded_invalid()]] - code - tests\test_escrow.py
- [[test_released_is_terminal()]] - code - tests\test_escrow.py
- [[test_released_to_released_invalid()]] - code - tests\test_escrow.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Escrow_State_Tests
SORT file.name ASC
```
