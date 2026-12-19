# B33KO x Hark Open - GAP AUDIT (G1..G37 + suite gaps S1..S8)

Status: Built = implemented + tested here; Partial; Missing; Not built (out of scope).

## Reconciled requirements (from PDF3 gap audit + HTML report)
- G1 Persistent memory, auto-injected: Built (agent/memory.py SQLite facts + core._system()).
- G2 Named long-running project threads: Built (projects in memory.py; CLI /project, Telegram /project, /api/projects).
- G3 Scheduled/proactive tasks: Built (scheduler.py + job_runner.py + cron_add/queue_add; default-deny when unattended).
- G4 Panels/action buttons: Built (dashboard approval cards + Telegram inline Approve/Deny).
- G5 Email/calendar: Built, config-gated (SMTP/IMAP + local ICS; live servers NOT run).
- G6 Ordering: Built, flag-gated (stripe_order, HARK_ENABLE_PAYMENTS=1, approval shows amount+payee).
- G7 Payments roadmap: Built, flag-gated (same adapter; live Stripe NOT called).
- G8 Slack/SMS: Built, flag-gated (channels_p3.py, HARK_ENABLE_CHANNELS=1; live NOT tested).
- G9 Google Calendar/Gmail OAuth two-way: Built, flag-gated mock transport (live OAuth NOT tested).
- G10 Image generation: Built, flag-gated (HARK_ENABLE_IMAGE_GEN=1, Pillow/SVG fallback; no external API).
- G11 Vector memory: Built (vector_memory.py deterministic local embeddings + keyword fallback).
- G12 Coding/docs/subagents/arena/SVG/landing/specialties: Built (24 tools + subagents + arena).
- G13 Never refuse URLs, fetch in code: Built (urlreader.py SSRF-guarded).
- G14 github_read/cron_add/queue_add/skydive_inspect: Built (github_read read-only SSRF-guarded;
  skydive_inspect via plugin else explicit configuration error).
- G15 Long input chunking (~2000 chars, recursive summary, cut disclosure): Built (long_input.py).
- G16 Queue long jobs, 'queued' reply, async result: Built (job_runner + queue_add).
- G17 Plain ASCII mode: Built (HARK_PLAIN_ASCII + UI toggle + /api/settings).
- G18 Provider fallback chain: Built (llm_chain.py ordered env-configured fallback + reporting).
- G19 Cloudflare Worker gateway: Built as flag-gated scaffold (NOT live-deployed).
- G20 Manifest plugins MCP+HTTP+approval: Built (plugins.py + examples.json, 20 templates).
- G21 Real MCP protocol (initialize/version/session-id/initialized/list/call): Built (McpSessionClient;
  mock-tested incl. rejection of uninitialized calls).
- G22 Docker Compose (Ollama + MCP servers): Built (Dockerfile + compose bound to 127.0.0.1; stack NOT started live).
- G23 Prompt plugin/delegation patch: Built (prompts.py dynamic section).
- G24 Landing page/deep links/QR/tg://: Built (b33ko-site/index.html).
- G25 BotFather/start handlers + docs: Built (telegram_bot.py modes + README section).
- G26 Catalog 17 cats/103 skills, truthful labels: Built (catalog.json 103 rows verified by test).
- G27 Home bento (Sample labels): Built (app.html bento, unbuilt cards say Sample).
- G28 Skill sheet (preview/Copy/sendData): Built (app.html modal).
- G29 Queue panels (fallback chain/safety/limits): Built (app.html + /api/status).
- G30 Plain-text toggle in UI: Built (app.html + /api/settings).
- G31 Deep-launch buttons + Add Group: Built (app.html; index.html).
- G32 Voice/photo/document handling: Built (workspace-confined download + clear unsupported notices).
- G33 Topics/group work: Built (topic/thread awareness + per-chat allow-list).
- G34 Websites build+publish: Partial (build/scaffold live; publish flag-gated, unverified).
- G35 Object store for large payloads: Built, flag-gated (local-dir driver; S3/R2 NOT configured).
- G36 Google sign-in (server-verified): Built, flag-gated (HARK_ENABLE_GOOGLE_SIGNIN=1; unverified until configured).
- G37 Local/HTTP/MCP manifest support: Built (plugins.py loaders; local + HTTP + MCP).

## Suite-level gaps (this build)
- S1 Live Telegram polling: Missing (no token; long-poll code present, NOT run live).
- S2 Live provider calls: Missing (no keys/daemon; fallback logic mock-tested).
- S3 Live MCP servers: Missing (protocol mock-tested only).
- S4 Live Docker stack: Missing (files syntax-verified only).
- S5 Live Worker deploy: Not built (scaffold only, flag-gated).
- S6 Live payments/channels/OAuth/object-store/publish: Missing (flag-gated adapters, mock/local-tested).
- S7 Production deployment + URL/persistence/auth verification: Missing (no host access/authorization).
- S8 Mascot 941959.png: Missing (master logo used; identity stays B33KO-only, no Biko borrowing).
