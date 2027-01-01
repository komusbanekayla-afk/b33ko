# B33KO delivery status

Branch: feat/unified-agent-gateway
No merge to master or production deployment.

## Cancellation-preserving recovery certification

| Item | Commit | CI evidence | State |
|---|---|---|---|
| Cancellation-preserving recovery after interrupted worker | 2f42216dd3bd2ce648d85aaa762d6a366f7e08cb | Run #68, 53184824972: Python, frontend, mobile passed; production deploy skipped | Certified |

## Durable notifications

| Piece | Commit | Read-back | CI evidence | State |
|---|---|---|---|---|
| SQLite durable notification queue, unique dedup key, FIFO sequence, pending/retry/delivered states, Telegram transport adapter | 96af5b752637e0ce3a0184ac5a0d766902596115 | Confirmed in hark-open/agent/notifications.py | Run #70, 53185229653: Python/frontend/mobile passed | Queue and transport module present and passing |
| Deduplication, FIFO ordering, idempotent acknowledgement, retry and Telegram-token gating tests | 7500caa18e8113948507721b9f4202fbc758f8ba | Confirmed in hark-open/tests/test_notifications.py | Run #71, 53185255424: Python/frontend/mobile passed | Passing |
| Authenticated dashboard notification list, enqueue and acknowledge API | 9f6103ec5fb3f6fb9bba8eff9e1b03adacdb8eec | Confirmed in hark-open/agent/web.py | Run #72, 53185377573: Python/frontend/mobile passed | Passing |
| Teams dashboard notification display and acknowledge UI | 9b2214facba93bc72e554a557a24ec8f534f56af | Confirmed in src/pages/Teams.tsx | Run #73, 53185416560: Python/frontend/mobile passed | Certified |
| End-to-end dashboard notification API delivery test | b4700a8c494221d0bb3c740e83f4ba96deb415a7 | Confirmed in hark-open/tests/test_orchestration_api.py | Run #74, 53185449617: Python failed; scanner falsely matched fixture `dashboard-task-complete-1`; frontend/mobile passed | Not certified |
| Secret-scanner fixture correction (renamed dedup fixture; test retained unchanged in behavior) | e2f2a49588a87367261c9abfbc862b66c6878ddd | Confirmed in test file; regex scan of fixture now has no matches | Run #76, 53185984724 | In progress at last check |

Dashboard API test verifies enqueue, duplicate suppression, list visibility, acknowledgement and delivered state. UI code fetches notifications and exposes acknowledgement. Teams UI change is certified by #73. Dashboard API delivery test remains uncertified until corrected run #76 passes.

Delivery semantics currently implemented: durable SQLite persistence, FIFO read order, idempotent enqueue by unique dedup key, acknowledgement idempotency, and failed-send requeue for retry. This is an at-least-once retry foundation, not a complete background delivery worker with lease/claim semantics. Dashboard delivery test failed run #74 due to a secret-scanner false positive in a test fixture; corrected fixture is awaiting run #76.

Telegram transport adapter is present but no messages have been sent. It requires B33KO_TELEGRAM_BOT_TOKEN. Telegram queue dispatch, retry worker and real Telegram delivery remain blocked/unverified until the token is configured and delivery worker is implemented/tested.

## Secrets vault

Vault implementation and tests:
- Encrypted local AES-GCM adapter and scoped storage: 05d66212df5f1c03c642aec30d58c69cde63415c, run #62 (53184414414) passed.
- Retrieval audit persistence fix: 1ea522d8159884a2d32875cd860a90b33bf14aa9; audit tests included in run #66 (53184738778) passed.
- Cryptography dependency: 7b28d6481b43a6b6670b2d448d4cb8ad6973b782, run #65 (53184514337) passed.
- Encryption, isolation and retrieval audit tests: e70a96967f058c6f4d3da5e8cface42232f02948, run #66 (53184738778) passed.
- Swappable key management adapter: 2cdd8c22e6db560fdc31cbb6c633aa274ee6870f, run #67 (53184765208) passed.
Local key material uses B33KO_VAULT_KEY (URL-safe base64 encoding of 32 bytes). No cloud KMS dependency.

## Earlier orchestration evidence

- SIGKILL subprocess restart test: 57ed9096f472f9b263bd3ea408bcd01b50bc8bdc, run #61 (53184359810), passed.
- Backend startup recovery: 52b529bb63c90bd080d4383407808dbf27495618, run #64 (53184478721), passed.
- Teams task API integration test: 8e7cebf7c6f76d4dc5d6a651d0965c77f674d2ec, run #56 (53183877301), passed.

## Remaining Phase 4

| Deliverable | State | Exact unblock requirement |
|---|---|---|
| Finish notification dashboard certification | Pending CI | Run #76 must pass after the non-secret fixture string correction |
| Complete Telegram notification dispatch | Blocked | B33KO_TELEGRAM_BOT_TOKEN and tested queue dispatcher/worker |
| Browser worker | DNS/egress and memory-limit tests certified; API integration not in branch | API-level submit/poll/retrieve/cancel test; successful staging HTTP smoke check |
| Telegram hardening | Not started | Allow-list, role checks, rate limiting and audit tests |
| Premium UI/accessibility | Not started | axe checks and mobile breakpoint evidence |
| Google OAuth scaffolding | Not started | Fake issuer, scopes, redirect/refresh/revocation and per-user isolation |
| OSINT workspace | Not started | Public-source connectors, provenance and ethical/legal guardrails |
| Learning engine | Not started | Guardrails, approvals, rollback and deterministic scenario |

Real model execution remains blocked until LLM_PROVIDER and LLM_MODEL plus one provider credential/config are supplied:
- GROQ_API_KEY (optional GROQ_BASE_URL), or
- OPENROUTER_API_KEY (optional OPENROUTER_BASE_URL), or
- LLM_BASE_URL and LLM_API_KEY for a compatible provider.
Ollama in a cloud container requires a reachable LLM_BASE_URL; container localhost is not the user's machine.

## Deployment and safety

- Feature branch only; no merge to master.
- No production deployment.
- Staging not verified.
- SQLite is single-node; multi-replica operation requires shared transactional storage or a single persistent worker.


## Browser worker staging certification — 2027-01-01

| Commit | CI run | Render staging deploy | HTTP smoke check | State |
|---|---|---|---|---|
| eaf2a38144b3502a8ec8c0daee277844a6d85fde | #84, 53192347176: Python, frontend, mobile passed | dep-dcs0dve7bikc73f6q2bg; live at https://b33ko.onrender.com | Not run | Memory-limit test present and passing |
| 670e7d97af2c5108ffbb0d4ede1a0f17bb397e37 | #85, 53193465427: Python, frontend, mobile passed; production deploy skipped | dep-dcs0i8k0916s73c62jk0; build succeeded and deploy live at https://b33ko.onrender.com | 2027-01-01T20:16:12Z: GET / and GET /api/tasks both HTTP 000; curl exit 6, could not resolve host b33ko.onrender.com from agent execution environment | DNS/egress code certified; staging smoke check blocked |

DNS rebinding protection is present in commit 670e7d97af2c5108ffbb0d4ede1a0f17bb397e37 and passing in run #85 (53193465427). Hostnames are resolved before connection, non-public resolved addresses are refused, and the connection is pinned to a validated resolved address. Tests prove private resolution is refused and public resolution is accepted.

The Render staging service is authorised by the user: service b33ko, https://b33ko.onrender.com, connected to feat/unified-agent-gateway (not master). Deployment dep-dcs0i8k0916s73c62jk0 is live, but HTTP smoke verification is blocked by DNS resolution failure from the available agent environment. Do not infer application health from Render deploy status alone.

Vercel staging is Blocked this session: no Vercel deployment access/integration available.

Browser-worker API integration test (submit → poll → retrieve → cancel through HTTP API) is not in branch. Do not proceed to Telegram hardening until the staging HTTP smoke check succeeds and API integration test is committed, read back, CI-passing and staged.
