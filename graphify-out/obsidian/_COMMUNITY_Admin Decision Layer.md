---
type: community
cohesion: 0.16
members: 42
---

# Admin Decision Layer

**Cohesion:** 0.16 - loosely connected
**Members:** 42 nodes

## Members
- [[AdminDecision]] - code - backend\models\admin_decision.py
- [[AdminDecisionResponse]] - code - backend\routers\admin.py
- [[Agent]] - code - backend\models\agent.py
- [[AgentInstallation]] - code - backend\models\agent_installation.py
- [[AgentStatus]] - code - backend\models\agent.py
- [[Base_1]] - code
- [[Base]] - code - backend\database.py
- [[CLIENT role must be rejected from analyticsdeveloper.]] - rationale - tests\test_admin_router.py
- [[Call Claude claude-sonnet-4-6 to moderate an agent listing.      Confidence]] - rationale - backend\services\ai_admin.py
- [[Called after every task completion inside a Celery worker.     Recalculates 24-]] - rationale - backend\services\circuit_breaker.py
- [[DecisionType]] - code - backend\models\admin_decision.py
- [[DeclarativeBase]] - code
- [[DeveloperAnalyticsResponse]] - code - backend\routers\analytics.py
- [[EscrowState]] - code - backend\models\task.py
- [[Execute an agent task via the proxy service.      Steps       1. Open a sync]] - rationale - backend\workers\task_worker.py
- [[FailureEntry]] - code - backend\routers\analytics.py
- [[HUMAN_ADMIN receives a list (may be empty).]] - rationale - tests\test_admin_router.py
- [[InstallConfig]] - code - backend\models\install_config.py
- [[Non-admin users must receive 403.]] - rationale - tests\test_admin_router.py
- [[Override an AI admin decision.     Updates AdminDecision record and Agent statu]] - rationale - backend\routers\admin.py
- [[OverrideRequest]] - code - backend\routers\admin.py
- [[POST admindecisions{id}override with approve sets agent.status=ACTIVE.]] - rationale - tests\test_admin_router.py
- [[Reset is_circuit_broken, set status back to ACTIVE, clear error_rate_24h.]] - rationale - backend\services\circuit_breaker.py
- [[Response must include all documented metric keys.]] - rationale - tests\test_admin_router.py
- [[Returns aggregated analytics for the authenticated developer across all their ag]] - rationale - backend\routers\analytics.py
- [[Review]] - code - backend\models\review.py
- [[Task]] - code - backend\models\task.py
- [[TaskResponse]] - code - backend\schemas\task.py
- [[TaskStatus]] - code - backend\models\task.py
- [[TaskStatusResponse]] - code - backend\schemas\task.py
- [[TaskSubmitRequest]] - code - backend\schemas\task.py
- [[TierConversion]] - code - backend\routers\analytics.py
- [[User]] - code - backend\models\user.py
- [[UserRole]] - code - backend\models\user.py
- [[_get_current_user()_2]] - code - backend\routers\analytics.py
- [[analytics.py]] - code - backend\routers\analytics.py
- [[developer_analytics()]] - code - backend\routers\analytics.py
- [[escrow.py]] - code - backend\services\escrow.py
- [[str]] - code
- [[task.py]] - code - backend\models\task.py
- [[task.py_1]] - code - backend\schemas\task.py
- [[transition()]] - code - backend\services\escrow.py

## Live Query (requires Dataview plugin)

```dataview
TABLE source_file, type FROM #community/Admin_Decision_Layer
SORT file.name ASC
```

## Connections to other communities
- 24 edges to [[_COMMUNITY_Agent Schemas & Validators]]
- 12 edges to [[_COMMUNITY_Auth & User Registration]]
- 9 edges to [[_COMMUNITY_Admin Router & AI Prompts]]
- 5 edges to [[_COMMUNITY_AI Admin Tests]]
- 5 edges to [[_COMMUNITY_Circuit Breaker Tests]]
- 5 edges to [[_COMMUNITY_Analytics & Admin Tests]]
- 3 edges to [[_COMMUNITY_App Entrypoint & Workers]]

## Top bridge nodes
- [[task.py]] - degree 10, connects to 3 communities
- [[AgentStatus]] - degree 25, connects to 2 communities
- [[Agent]] - degree 20, connects to 2 communities
- [[User]] - degree 18, connects to 2 communities
- [[UserRole]] - degree 18, connects to 2 communities