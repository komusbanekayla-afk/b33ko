# B33KO x Hark Open - INVENTORY (actual files on disk, 18 Dec 2026)

Legend: HAVE = present and readable; MISSING = referenced but not on disk.

## 1. Reference inputs (HAVE, read-only reference)
- input_refs/1797543612214_xh5trc5og.pdf (90 KB, 39 pp) - Hark Open suite spec + Python source listing.
- input_refs/1797557111099_wgx4ihai1.pdf (135 KB, 24 pp) - B33KO Agent OS v1.0 FastAPI docs + source appendix.
- input_refs/1797570840161_5bn5itujo.pdf (325 KB, 92 pp) - complete package: gap audit G1..G36,
  builder prompt, full source, catalog.json, plugins/examples.json, site, skill.
- input_refs/1797573691221_dli4yhdbu.html (57 KB) - exhaustive build & audit report G1..G37.
- uploads/1797579250902_k2nf4lc83.png (2.3 MB) - brand campaign collage (HAVE, inspected).
- uploads/1797579250970_5gmz55fa1.png (756 KB) - master B33KO logo (HAVE, inspected).
- uploads/1797579251020_3wxz7pfkl.png (1.6 MB) - business flyer (HAVE, inspected).
- seed_catalog.json (15 KB) - 103 reconciled catalog rows extracted from PDF3 (HAVE).

## 2. Prior deliverable in this workspace (HAVE, preserved as recoverable reference)
- Vite + React + TS dashboard (src/*), 20 Vercel serverless routes (api/*),
  Supabase schema + seeds, migrations/001_init.sql, tests/, docs/, BUILD_ID.
- Public preview reference (external, untouched): b33ko-hark-open-preview-1f8w.arcada.app.

## 3. New ground-up suite (built by this change)
- hark-open/ - Python 3.11+ backend (agent, tools, tests, configs). HAVE after build.
- b33ko-site/index.html + app.html - launch page + dashboard/Telegram Mini App. HAVE after build.
- cloudflare-worker-gateway/src/worker.ts - flag-gated Worker scaffold. HAVE after build.
- web-engineering/ - SKILL.md + references + checklists + templates + check script.
- GAP_AUDIT.md, INVENTORY.md (this file), TRACEABILITY.md, BUILD_PLAN.md.
- build-evidence/ - recorded test output, server smoke log, build report.
- b33ko-hark-suite.zip - portable project ZIP (HAVE after build).

## 4. Gaps (MISSING, reported honestly)
- M1 b33ko-hark-suite.zip original / b33ko-agent-os-v1.zip (prior creations, never transferred).
- M2 Preview dashboard source (separate creation, not verifiable).
- M3 Mascot file 941959.png (named in brief, not in uploads; master logo used instead).
- M4 TELEGRAM_BOT_TOKEN for @b33ko_bot + TELEGRAM_ALLOWED_IDS (live bot unverified).
- M5 OPENROUTER_API_KEY, GROQ_API_KEY, GEMINI_API_KEY, OLLAMA_BASE_URL/daemon.
- M6 CLOUDFLARE_API_TOKEN/ZONE_ID, Stripe/Slack/SMS/Google OAuth creds, object-store creds.
- M7 Production host access + user authorization for live deployment verification.
- M8 No Biko OS / Biko Markets material anywhere in workspace (isolation holds trivially).
