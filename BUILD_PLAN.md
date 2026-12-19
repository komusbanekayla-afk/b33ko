# B33KO x Hark Open - BUILD PLAN (P1 -> P2 -> P3)

Constraints: Python 3.11+, stdlib first, Ollama default, graceful optional deps,
127.0.0.1:8787 default, token on every /api route, default-deny approvals,
workspace confinement, no secrets in code/prompts/logs, ASCII docs.

## P1 (core agent + execution) - build first
1. agent/llm.py + llm_chain.py (ordered fallback, timeouts, provider reporting).
2. agent/memory.py (facts, projects, messages, summaries, jobs, runs, approvals audit, migrate()).
3. agent/sandbox.py, scheduler.py, long_input.py, specialties.py, subagents.py, arena.py, prompts.py.
4. agent/tools/* (assistant, comms, web, coding, docs, design, workflows, ext_tools, commerce, netsafe) + registry + builtin.
5. agent/urlreader.py, jobs.py, job_runner.py, plugins.py (MCP session client), vector_memory.py.
6. agent/web.py (stdlib HTTP, /api/* token auth, CORS gate) + main.py (CLI + --telegram + --serve).
7. tests/test_agent.py, test_plugins.py, test_scheduler.py, test_catalog.py, test_registry.py, test_migration.py.

## P2 (site + telegram + oauth)
8. b33ko-site/index.html (landing, deep links, QR) + app.html (dashboard/Mini App, bento, skill sheet, queue panels, ascii toggle).
9. agent/telegram_bot.py (inline Approve/Deny, /project threads, media, topics) + tests/test_telegram.py.
10. Google sign-in (flag-gated, server-verified) in web.py + app.html button + README BotFather docs.
11. tests/test_web.py (auth, approvals, settings, status, projects, signin) + UI checks (ui_check.py).

## P3 (gated adapters + packaging)
12. channels_p3.py, google_oauth.py, objectstore.py, commerce/shipping flags, worker.ts scaffold, Dockerfile + compose.
13. tests/test_extensions_p1_p3.py, test_security.py (injection, SSRF, traversal, secrets scan).
14. web-engineering/ skill checks (check.py), one recorded test command, build report, ZIP.

## Acceptance gates
- One command runs ALL suites; evidence saved in build-evidence/ with exact pass/skip/fail.
- Labels (In v1.0 / Record only / Blueprint / Sample) verified by test_catalog.py.
- Local server smoke on 127.0.0.1:8787: auth deny without token, status/projects/approvals/settings with token.
- app.html phone-width (390px) DOM check: controls present, no console/network errors (static check).
- Pre-launch + security checklists graded PASS/FAIL/NOT APPLICABLE in build report.
- ZIP contains full source + docs + evidence; no secrets inside (verified by scan).
