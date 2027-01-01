# B33KO delivery status

Last updated: 2027-01-01
Working branch: feat/unified-agent-gateway
No production deployment or merge performed.

## Orchestration verification (current evidence)

The GitHub Actions run for commit 85a168e368b6e05092098730e3f4e7ebf0f5b751 ran the Python suite:
- 98 tests discovered.
- 97 passed, 1 failed.
- Failure: test_authenticated_create_read_cancel expected GET /api/tasks/{id} to return 200, received 404.
- Raw run: https://github.com/komusbanekayla-afk/b33ko/actions/runs/53177677518
- Failure root cause found in agent/web.py: task-detail route split the URL into three path segments but checked for two.
- Fix committed as 9b3f727e22e00568eef52a68a736304b3712a20c: correct task detail route segment parsing.
- The fix has NOT yet been executed by CI. No passing post-fix run is currently available.

## Implemented and verified
- None of the new orchestration end-to-end claims are promoted to verified yet.
- The existing frontend CI job and mobile build passed in run 53177677518; this is not evidence for Python orchestration.

## In Progress
- Durable SQLite task storage: implementation and restart/idempotency unit test exist; suite had one unrelated API route failure. Re-run required after route fix.
- Retry/backoff: implementation and retry test exist; test passed in the 98-test run.
- Idempotency: implementation and unit/API tests exist; tests passed in the 98-test run.
- Queued cancellation: implementation and unit/API test exist; tests passed in the 98-test run.
- Structured event history and trace IDs: implementation and test exist; test passed in the 98-test run.
- Authenticated API create/cancel: API test exists; create/cancel portion reached detail lookup, then failed on detail GET. Re-run required.
- Task detail API: route bug fixed in commit 9b3f727e22e00568eef52a68a736304b3712a20c; not yet verified.
- Teams UI integration: code submits and polls through Vercel proxy; no browser/API integration test or end-to-end evidence yet.
- Department dependency/delegation: store-level parent/dependency test passed in the 98-test run; actual Teams-to-agent delegation not yet proven.
- Cooperative cancellation: cancellation checks are present between agent loop steps and tool calls. No deterministic in-flight cancellation test yet.

## Blocked / not proven
- Full suite green after latest fix: awaiting CI execution of commit 9b3f727e22e00568eef52a68a736304b3712a20c.
- Scripted Teams -> orchestrator -> agent -> result -> Teams demo: no demo script/output currently verified.
- Process restart in the middle of a running task: not tested.
- Mid-flight cancellation: not tested; provider calls already in flight cannot be forcibly interrupted by current cooperative mechanism.
- Genuine model execution: requires a supported provider configuration. Hark defaults to Ollama localhost unless configured. For cloud execution, set supported LLM_PROVIDER, LLM_MODEL and provider-specific credentials/base URL as required by hark-open/agent/llm.py; do not point cloud Ollama at localhost unless Ollama runs in the same container.
- Staging end-to-end execution: no staging evidence available.

## SQLite limitation
TaskStore uses a local SQLite file with WAL and busy timeout. It is suitable for a single process/node staging-like run with durable local disk. It is NOT a shared multi-replica store. Render ephemeral filesystem/restarts may lose data unless a persistent disk is configured; concurrent multi-replica workers are not supported. Dependency records are persisted, but automatic department fan-out/worker scheduling is not established. Do not describe this as distributed orchestration.

## Test inventory
- hark-open/tests/test_orchestration.py: restart/idempotency, dependency ordering, retry, queued cancellation, event/trace checks.
- hark-open/tests/test_orchestration_api.py: authenticated create/detail/cancel and idempotent duplicate request. One API route test failed before the route fix.
- No test currently proves Teams browser submission/monitoring or deterministic cooperative cancellation while the agent is executing.

## Current branch state
- Latest branch commit: 9b3f727e22e00568eef52a68a736304b3712a20c.
- CI run 53177677518 tested the previous commit 85a168e368b6e05092098730e3f4e7ebf0f5b751, not the latest fix.
- No post-fix workflow run was visible at time of update.

## Release policy
Stay on feat/unified-agent-gateway. Do not merge, deploy to production, send external messages, provision paid resources, or mutate third-party accounts without explicit approval.
