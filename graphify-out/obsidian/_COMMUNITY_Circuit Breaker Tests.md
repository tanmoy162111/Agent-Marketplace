---
type: community
cohesion: 0.22
members: 11
---

# Circuit Breaker Tests

**Cohesion:** 0.22 - loosely connected
**Members:** 11 nodes

## Members
- [[Build a minimal mock sync Session.]] - rationale - tests\test_circuit_breaker.py
- [[If already circuit-broken, no second SUSPENDED write or email.]] - rationale - tests\test_circuit_breaker.py
- [[_make_sync_db()]] - code - tests\test_circuit_breaker.py
- [[error_rate = 12% — circuit MUST trip, status → SUSPENDED.]] - rationale - tests\test_circuit_breaker.py
- [[error_rate = 5% — circuit must NOT trip.]] - rationale - tests\test_circuit_breaker.py
- [[reset_circuit_breaker sets is_circuit_broken=False, status=ACTIVE, error_rate_24]] - rationale - tests\test_circuit_breaker.py
- [[test_already_broken_does_not_re_trip()]] - code - tests\test_circuit_breaker.py
- [[test_circuit_breaker.py]] - code - tests\test_circuit_breaker.py
- [[test_no_trip_when_error_rate_below_threshold()]] - code - tests\test_circuit_breaker.py
- [[test_reset_clears_circuit_breaker()]] - code - tests\test_circuit_breaker.py
- [[test_trips_when_error_rate_exceeds_threshold()]] - code - tests\test_circuit_breaker.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Circuit_Breaker_Tests
SORT file.name ASC
```

## Connections to other communities
- 5 edges to [[_COMMUNITY_Admin Decision Layer]]

## Top bridge nodes
- [[error_rate = 5% — circuit must NOT trip.]] - degree 2, connects to 1 community
- [[error_rate = 12% — circuit MUST trip, status → SUSPENDED.]] - degree 2, connects to 1 community
- [[If already circuit-broken, no second SUSPENDED write or email.]] - degree 2, connects to 1 community
- [[Build a minimal mock sync Session.]] - degree 2, connects to 1 community
- [[reset_circuit_breaker sets is_circuit_broken=False, status=ACTIVE, error_rate_24]] - degree 2, connects to 1 community