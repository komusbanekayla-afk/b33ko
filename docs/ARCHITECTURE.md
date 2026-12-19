# Architecture (b33ko-ops-20261218-01)
Dashboard (Vite+React+TS+Tailwind, no secrets) -> Vercel serverless api/*.js
(CORS, rate limit 120/min/IP, Supabase JWT role or APP_API_KEY bootstrap, validation,
audit+activity, default deny) -> Supabase Postgres (15 tables, no credentials stored).
Worker: POST /api/worker tick (cron/button/API) fires due schedules, claims jobs with
5-min leases, executes note / web_fetch (SSRF-guarded) / llm (live provider only) /
telegram_notify (token + allow-list + approval gate). Lifecycle: draft->queued->running
->done|failed|cancelled, needs_approval->done requires approved approval. Provider
order ollama->openrouter->groq->gemini; mode=live only via passing probe.
