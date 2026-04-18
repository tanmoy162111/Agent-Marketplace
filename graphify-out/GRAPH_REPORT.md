# Graph Report - .  (2026-04-18)

## Corpus Check
- Corpus is ~10,474 words - fits in a single context window. You may not need a graph.

## Summary
- 319 nodes · 577 edges · 39 communities detected
- Extraction: 73% EXTRACTED · 27% INFERRED · 0% AMBIGUOUS · INFERRED: 158 edges (avg confidence: 0.54)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Admin Decision Layer|Admin Decision Layer]]
- [[_COMMUNITY_Auth & User Registration|Auth & User Registration]]
- [[_COMMUNITY_Agent Schemas & Validators|Agent Schemas & Validators]]
- [[_COMMUNITY_Backend Dependencies|Backend Dependencies]]
- [[_COMMUNITY_Agents Router|Agents Router]]
- [[_COMMUNITY_Admin Router & AI Prompts|Admin Router & AI Prompts]]
- [[_COMMUNITY_App Entrypoint & Workers|App Entrypoint & Workers]]
- [[_COMMUNITY_Proxy Tests|Proxy Tests]]
- [[_COMMUNITY_AI Admin Tests|AI Admin Tests]]
- [[_COMMUNITY_Sandbox Tests|Sandbox Tests]]
- [[_COMMUNITY_Settings & Celery Config|Settings & Celery Config]]
- [[_COMMUNITY_Circuit Breaker Tests|Circuit Breaker Tests]]
- [[_COMMUNITY_Sandbox Build Tests|Sandbox Build Tests]]
- [[_COMMUNITY_Analytics & Admin Tests|Analytics & Admin Tests]]
- [[_COMMUNITY_Escrow State Tests|Escrow State Tests]]
- [[_COMMUNITY_Encryption Tests|Encryption Tests]]
- [[_COMMUNITY_Installations Router Tests|Installations Router Tests]]
- [[_COMMUNITY_Model Schema Tests|Model Schema Tests]]
- [[_COMMUNITY_Tasks Router Tests|Tasks Router Tests]]
- [[_COMMUNITY_Agents Router Tests|Agents Router Tests]]
- [[_COMMUNITY_Auth Service Tests|Auth Service Tests]]
- [[_COMMUNITY_Next.js Frontend Stack|Next.js Frontend Stack]]
- [[_COMMUNITY_Auth Schema Tests|Auth Schema Tests]]
- [[_COMMUNITY_Auth Router Tests|Auth Router Tests]]
- [[_COMMUNITY_Root Layout|Root Layout]]
- [[_COMMUNITY_Homepage|Homepage]]
- [[_COMMUNITY_Agent Card Component|Agent Card Component]]
- [[_COMMUNITY_Health Check Tests|Health Check Tests]]
- [[_COMMUNITY_Init Modules A|Init Modules A]]
- [[_COMMUNITY_Init Modules B|Init Modules B]]
- [[_COMMUNITY_Init Modules C|Init Modules C]]
- [[_COMMUNITY_Init Modules D|Init Modules D]]
- [[_COMMUNITY_Init Modules E|Init Modules E]]
- [[_COMMUNITY_Init Modules F|Init Modules F]]
- [[_COMMUNITY_Next.js TS Env|Next.js TS Env]]
- [[_COMMUNITY_Tailwind Config|Tailwind Config]]
- [[_COMMUNITY_Browse Page|Browse Page]]
- [[_COMMUNITY_Developer Dashboard|Developer Dashboard]]
- [[_COMMUNITY_Init Modules G|Init Modules G]]

## God Nodes (most connected - your core abstractions)
1. `AgentStatus` - 25 edges
2. `Agent` - 20 edges
3. `UserRole` - 18 edges
4. `User` - 18 edges
5. `DecisionType` - 17 edges
6. `Base` - 15 edges
7. `Backend Runtime Dependencies` - 14 edges
8. `TaskStatus` - 13 edges
9. `AdminDecision` - 12 edges
10. `EscrowState` - 11 edges

## Surprising Connections (you probably didn't know these)
- `Mock an anthropic.types.Message with text content.` --uses--> `DecisionType`  [INFERRED]
  tests\test_ai_admin.py → backend\models\admin_decision.py
- `High-confidence approve → AdminDecision with decision=approve.` --uses--> `DecisionType`  [INFERRED]
  tests\test_ai_admin.py → backend\models\admin_decision.py
- `Confidence < 0.75 → decision overridden to hold regardless of AI output.` --uses--> `DecisionType`  [INFERRED]
  tests\test_ai_admin.py → backend\models\admin_decision.py
- `blog generator with send_email output should be flagged.` --uses--> `DecisionType`  [INFERRED]
  tests\test_ai_admin.py → backend\models\admin_decision.py
- `If Claude returns non-JSON, decision defaults to hold with confidence=0.` --uses--> `DecisionType`  [INFERRED]
  tests\test_ai_admin.py → backend\models\admin_decision.py

## Hyperedges (group relationships)
- **Backend Runtime Stack** — requirements_fastapi, requirements_uvicorn, requirements_pydantic, requirements_sqlalchemy, requirements_asyncpg, requirements_psycopg2, requirements_celery, requirements_redis, requirements_cryptography, requirements_httpx, requirements_anthropic, requirements_pydantic_settings, requirements_python_dotenv [EXTRACTED 1.00]
- **Backend Test/Dev Stack** — requirementsdev_pytest, requirementsdev_pytest_asyncio, requirementsdev_httpx, requirementsdev_respx [EXTRACTED 1.00]
- **Async Database Stack** — requirements_sqlalchemy, requirements_asyncpg, requirements_psycopg2 [INFERRED 0.85]
- **Async Task Queue Stack** — requirements_celery, requirements_redis [INFERRED 0.90]
- **Next.js Frontend Stack** — frontend_readme_nextjs, frontend_readme_create_next_app, frontend_readme_geist_font, frontend_readme_vercel, frontend_readme_app_page_tsx [EXTRACTED 1.00]

## Communities

### Community 0 - "Admin Decision Layer"
Cohesion: 0.16
Nodes (37): AdminDecisionResponse, AdminDecision, DecisionType, OverrideRequest, Override an AI admin decision.     Updates AdminDecision record and Agent statu, Agent, AgentStatus, AgentInstallation (+29 more)

### Community 1 - "Auth & User Registration"
Cohesion: 0.13
Nodes (12): _fetch_active_agent(), _fetch_installation(), _get_current_user(), install_agent(), _list_installations(), uninstall_agent(), update_config(), _fetch_active_agent() (+4 more)

### Community 2 - "Agent Schemas & Validators"
Cohesion: 0.16
Nodes (14): AgentCategory, AgentRegisterRequest, AgentRegisterResponse, AgentResponse, PricingTier, SandboxResult, Proxy that allows monkeypatching _get_current_user in tests., RegisterRequest (+6 more)

### Community 3 - "Backend Dependencies"
Cohesion: 0.17
Nodes (20): Async Python Backend Stack, Anthropic SDK 0.28.0, asyncpg 0.30.0, Backend Runtime Dependencies, Celery 5.4.0 (redis), cryptography 43.0.3, FastAPI 0.115.0, httpx 0.28.0 (+12 more)

### Community 4 - "Agents Router"
Cohesion: 0.14
Nodes (14): _current_user_proxy(), _get_current_user(), list_active_agents(), list_agents(), register_agent(), _format_failure_report(), Send a sandbox failure report email. No-ops if RESEND_API_KEY is not set., Notify a developer their agent has been auto-suspended. No-ops if RESEND_API_KEY (+6 more)

### Community 5 - "Admin Router & AI Prompts"
Cohesion: 0.18
Nodes (11): _get_current_user(), get_decision(), list_decisions(), override_decision(), _build_prompt(), moderate_agent_listing(), record_task_result(), record_task_result_sync() (+3 more)

### Community 6 - "App Entrypoint & Workers"
Cohesion: 0.2
Nodes (10): forward_to_agent(), proxy_request_sync(), Synchronous version of run_proxy for use inside Celery tasks.     Fetches agent, run_proxy(), sanitise_input(), _sanitise_string(), scan_output(), _stringify() (+2 more)

### Community 7 - "Proxy Tests"
Cohesion: 0.12
Nodes (0): 

### Community 8 - "AI Admin Tests"
Cohesion: 0.27
Nodes (11): _make_agent(), _make_claude_response(), Mock an anthropic.types.Message with text content., High-confidence approve → AdminDecision with decision=approve., Confidence < 0.75 → decision overridden to hold regardless of AI output., blog generator with send_email output should be flagged., If Claude returns non-JSON, decision defaults to hold with confidence=0., test_low_confidence_forces_hold() (+3 more)

### Community 9 - "Sandbox Tests"
Cohesion: 0.38
Nodes (10): _build_happy_path_payload(), _build_max_payload(), _build_min_payload(), _build_missing_required_payload(), _default_value(), _inject_special_chars(), _max_value(), _output_schema_satisfied() (+2 more)

### Community 10 - "Settings & Celery Config"
Cohesion: 0.22
Nodes (8): BaseSettings, Settings, Celery broker must equal settings.redis_url., execute_task must be importable and registered with Celery., Task must accept task_id as its sole argument., test_celery_app_broker_matches_redis_url(), test_execute_task_is_registered(), test_execute_task_signature()

### Community 11 - "Circuit Breaker Tests"
Cohesion: 0.22
Nodes (10): _make_sync_db(), error_rate = 5% — circuit must NOT trip., error_rate = 12% — circuit MUST trip, status → SUSPENDED., If already circuit-broken, no second SUSPENDED write or email., Build a minimal mock sync Session., reset_circuit_breaker sets is_circuit_broken=False, status=ACTIVE, error_rate_24, test_already_broken_does_not_re_trip(), test_no_trip_when_error_rate_below_threshold() (+2 more)

### Community 12 - "Sandbox Build Tests"
Cohesion: 0.27
Nodes (4): make_agent(), test_run_sandbox_all_pass(), test_run_sandbox_returns_latency(), test_run_sandbox_t2_fail_on_500()

### Community 13 - "Analytics & Admin Tests"
Cohesion: 0.22
Nodes (5): test_analytics_requires_developer_role(), test_analytics_returns_expected_keys(), test_list_decisions_requires_human_admin(), test_list_decisions_returns_list_for_admin(), test_override_approve_sets_agent_active()

### Community 14 - "Escrow State Tests"
Cohesion: 0.25
Nodes (0): 

### Community 15 - "Encryption Tests"
Cohesion: 0.43
Nodes (5): make_settings_with_key(), Fernet uses random IV — same plaintext produces different ciphertext., test_decrypt_round_trips(), test_encrypt_different_each_call(), test_encrypt_returns_string()

### Community 16 - "Installations Router Tests"
Cohesion: 0.48
Nodes (5): make_mock_client_user(), test_install_agent_not_found(), test_list_installations_returns_200(), test_uninstall_not_found(), test_update_config_not_found()

### Community 17 - "Model Schema Tests"
Cohesion: 0.29
Nodes (0): 

### Community 18 - "Tasks Router Tests"
Cohesion: 0.48
Nodes (5): make_mock_active_agent(), make_mock_client_user(), test_get_task_status_not_found(), test_submit_task_agent_not_found(), test_submit_task_invalid_tier()

### Community 19 - "Agents Router Tests"
Cohesion: 0.4
Nodes (2): make_mock_user(), test_register_agent_non_developer_rejected()

### Community 20 - "Auth Service Tests"
Cohesion: 0.33
Nodes (0): 

### Community 21 - "Next.js Frontend Stack"
Cohesion: 0.5
Nodes (5): app/page.tsx Entry Point, create-next-app Bootstrapper, Geist Font (Vercel), Next.js Frontend, Vercel Deployment Platform

### Community 22 - "Auth Schema Tests"
Cohesion: 0.5
Nodes (0): 

### Community 23 - "Auth Router Tests"
Cohesion: 0.67
Nodes (0): 

### Community 24 - "Root Layout"
Cohesion: 1.0
Nodes (0): 

### Community 25 - "Homepage"
Cohesion: 1.0
Nodes (0): 

### Community 26 - "Agent Card Component"
Cohesion: 1.0
Nodes (0): 

### Community 27 - "Health Check Tests"
Cohesion: 1.0
Nodes (0): 

### Community 28 - "Init Modules A"
Cohesion: 1.0
Nodes (0): 

### Community 29 - "Init Modules B"
Cohesion: 1.0
Nodes (0): 

### Community 30 - "Init Modules C"
Cohesion: 1.0
Nodes (0): 

### Community 31 - "Init Modules D"
Cohesion: 1.0
Nodes (0): 

### Community 32 - "Init Modules E"
Cohesion: 1.0
Nodes (0): 

### Community 33 - "Init Modules F"
Cohesion: 1.0
Nodes (0): 

### Community 34 - "Next.js TS Env"
Cohesion: 1.0
Nodes (0): 

### Community 35 - "Tailwind Config"
Cohesion: 1.0
Nodes (0): 

### Community 36 - "Browse Page"
Cohesion: 1.0
Nodes (0): 

### Community 37 - "Developer Dashboard"
Cohesion: 1.0
Nodes (0): 

### Community 38 - "Init Modules G"
Cohesion: 1.0
Nodes (0): 

## Knowledge Gaps
- **10 isolated node(s):** `Send a sandbox failure report email. No-ops if RESEND_API_KEY is not set.`, `Notify a developer their agent has been auto-suspended. No-ops if RESEND_API_KEY`, `Encrypt a developer endpoint URL using Fernet symmetric encryption.`, `Decrypt a previously encrypted endpoint URL.`, `Fernet uses random IV — same plaintext produces different ciphertext.` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Root Layout`** (2 nodes): `layout.tsx`, `RootLayout()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Homepage`** (2 nodes): `page.tsx`, `Home()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Agent Card Component`** (2 nodes): `AgentCard()`, `AgentCard.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Health Check Tests`** (2 nodes): `test_health_returns_ok()`, `test_health.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Init Modules A`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Init Modules B`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Init Modules C`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Init Modules D`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Init Modules E`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Init Modules F`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Next.js TS Env`** (1 nodes): `next-env.d.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Tailwind Config`** (1 nodes): `tailwind.config.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Browse Page`** (1 nodes): `page.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Developer Dashboard`** (1 nodes): `page.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Init Modules G`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AgentStatus` connect `Admin Decision Layer` to `Agent Schemas & Validators`, `Circuit Breaker Tests`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Why does `DecisionType` connect `Admin Decision Layer` to `AI Admin Tests`, `Admin Router & AI Prompts`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Why does `Settings` connect `Settings & Celery Config` to `App Entrypoint & Workers`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `AgentStatus` (e.g. with `Base` and `AdminDecisionResponse`) actually correct?**
  _`AgentStatus` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 18 inferred relationships involving `Agent` (e.g. with `Base` and `AdminDecisionResponse`) actually correct?**
  _`Agent` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Are the 16 inferred relationships involving `UserRole` (e.g. with `Base` and `AdminDecisionResponse`) actually correct?**
  _`UserRole` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Are the 16 inferred relationships involving `User` (e.g. with `Base` and `AdminDecisionResponse`) actually correct?**
  _`User` has 16 INFERRED edges - model-reasoned connections that need verification._