# B33KO x Hark Open - BUILD REPORT (ground-up suite, 18 Dec 2026)

Build: b33ko-python-suite-20261218-03 (delta: Mini App parity - /api/memory|/api/jobs POST|/api/cron, projects/memory/enqueue/cron panels, initData honesty note; prior 02 delta: approvals/security/chunking/mcp_client, states, backoff+breaker, DENIED_NO_APPROVER, bento/categories, worker loop, 5 new docs). ASCII only. No live external services claimed.

## What was built
- hark-open/ Python 3.11+ backend: agent/core.py (loop + approval gate), ToolRegistry,
  Specialties, Memory (facts/projects/messages/summaries/jobs/runs/approvals_audit),
  JobStore + JobRunner, web.py (127.0.0.1:8787, token on /api/*), main.py (CLI/serve/telegram).
- 24 baseline tools + github_read, skydive_inspect, cron_add, queue_add, stripe_order
  (flag-gated), generate_image_asset (flag-gated), publish_site (flag-gated + approval).
- Ordered LLM fallback (llm_chain.py) with timeouts and provider reporting.
- Real MCP lifecycle (initialize, protocol-version header, Mcp-Session-Id, initialized
  notification, tools/list, tools/call); local/HTTP/MCP manifests; 20 plugin templates.
- Chunked long input (~2000 chars, recursive summaries, explicit cut disclosure).
- b33ko-site/index.html (deep links, QR, tg://) + app.html (dashboard/Mini App: bento
  with Sample labels, skill sheet + Copy + sendData, ascii toggle, live status/safety
  panels, approvals, queue, deep-launch, Add Group, gated Google sign-in).
- telegram_bot.py (inline Approve/Deny, /project threads, media, topics).
- Flag-gated P3: Stripe, Slack/SMS, Google OAuth, object store, publishing, Worker
  scaffold (cloudflare-worker-gateway/src/worker.ts), Google sign-in (server-verified).
- Dockerfile + localhost-bound docker-compose.yml; web-engineering skill + check.py.
- Docs: GAP_AUDIT.md, INVENTORY.md, TRACEABILITY.md, BUILD_PLAN.md, README, .env.example.

## Test evidence (exact)
- One command: ./run_all.sh -> build-evidence/all_tests.log
- Python suites: Ran 66 tests, 66 pass, 0 fail, 0 skipped. (local + mock only)
- web-engineering/check.py: 14/14 PASS.
- ui_check.py (app.html DOM, phone width): 17/17 PASS.
- server_smoke.py (live localhost server): 11/11 PASS (auth deny, endpoints, catalog
  103 rows, idempotent 404s, restart recovery).
- edge_probe.py: 4/4 PASS (malformed JSON, oversized body, bad route, bad method).
- worker.ts: tsc --noEmit PASS (scaffold, Flag-gated, deploy Unverified).
- Browser rendering / console / network at phone width: NOT TESTED (no browser in
  environment; static DOM checks pass). Live external services: NOT TESTED (no creds).

## Pre-launch checklist grades
- All tests pass in one recorded command: PASS
- Auth deny without token verified: PASS
- Labels truthful: PASS (test_catalog.py enforces counts)
- No secrets in repo: PASS (secrets scan clean)
- Phone-width UI check: PASS (static; live browser NOT TESTED)
- Backup/restore path documented: PASS (SQLite file copy + /api data endpoints)

## Security checklist grades
- Approval default-deny incl. nested/unattended: PASS
- SSRF + redirect checks: PASS (unit-tested; live egress NOT TESTED)
- Workspace confinement + traversal tests: PASS
- Sandbox limits + scrubbed env: PASS
- Prompt-injection framing: PASS (UNTRUSTED prefixes + system prompt)
- Token auth + CORS gate + localhost default: PASS

## Deployment
- Fresh independent production deployment of the PYTHON suite: BLOCKED - no host
  access and no user authorization for live deployment; Docker stack files are
  syntax/file-verified only, never started live.
- The existing React + Vercel deliverable in this workspace is preserved and was
  redeployed with a pointer to this suite (docs + ZIP download).

## Missing inputs (unchanged)
M1 original ZIPs, M2 preview source, M3 mascot 941959.png, M4-M6 credentials,
M7 production host access/authorization.
