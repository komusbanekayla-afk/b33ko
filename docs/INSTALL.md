# Installation
1. npm ci  2. cp .env.example .env (fill server values; never commit)
3. Apply migrations/001_init.sql in Supabase  4. node scripts/seed.mjs
5. npm run build; deploy to Vercel with env vars  6. Sign in (first user = admin)
7. Run Diagnostics, probe integrations, run worker tick.
Telegram webhook: set TELEGRAM_WEBHOOK_SECRET, deploy, call setWebhook with
<APP>/api/telegram?webhook=1&secret=<SECRET>.
