# B33KO Operations Platform

B33KO: Busy as a Bee - An autonomous AI operating system.

[![Production Status](https://img.shields.io/badge/status-LIVE-brightgreen)](https://b33ko-ops.vercel.app)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Links

- **Production**: https://b33ko-ops.vercel.app
- **GitHub**: https://github.com/komusbanekayla-afk/b33ko
- **Telegram Bot**: @b33ko_bot

## Routes

| Route | Description | Auth |
|-------|-------------|------|
| `/` | Dashboard home | Required |
| `/login` | Login page | Public |
| `/agents` | Agent management | Admin/Operator |
| `/tasks` | Task queue | Required |
| `/catalog` | Skills catalog | Public read |
| `/api/health` | Health check | - |
| `/api/users` | User management | Required |
| `/api/telegram` | Telegram webhook | Secret token |

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| SUPABASE_URL | Yes | Supabase project URL |
| SUPABASE_SERVICE_ROLE_KEY | Yes | Server-side Supabase key |
| VITE_SUPABASE_ANON_KEY | Yes | Public Supabase key |
| TELEGRAM_BOT_TOKEN | Yes | Bot token from @BotFather |
| TELEGRAM_ALLOWED_IDS | No | Allowed user IDs (comma-separated) |
| TELEGRAM_WEBHOOK_SECRET | No | Webhook secret token |

## Development

```bash
npm install
npm run dev
```

## Build

```bash
npm run build
```

## Deploy

```bash
# Vercel
npx vercel --token=$VERCEL_TOKEN --yes
npx vercel --token=$VERCEL_TOKEN --prod --yes
```

## Testing

```bash
npm test
```

## Security

- All API endpoints return 401 without authentication
- Database returns 503 if credentials not configured
- Telegram webhook validates X-Telegram-Bot-Api-Secret-Token

## Status Labels

- **OPERATIONAL**: Fully functional with real credentials
- **MOCK**: Running without database, limited functionality
- **BLOCKED**: Requires configuration before use