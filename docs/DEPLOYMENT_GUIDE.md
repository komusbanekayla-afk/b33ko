# B33KO Full Deployment Guide
# Created: December 19, 2026

---

## Table of Contents
1. Overview
2. Prerequisites
3. Environment Configuration
4. Local Development Setup
5. Vercel Deployment
6. Supabase Integration
7. Telegram Bot Setup
8. Testing
9. Troubleshooting

---

## 1. Overview

B33KO is a complete AI Operating Environment consisting of:
- **Frontend**: React + TypeScript SPA
- **Backend**: Vercel Functions (23 API endpoints)
- **Database**: Supabase
- **Bot**: Telegram integration (@Be3ko_bot)
- **Agent**: OM Agent Python system

---

## 2. Prerequisites

### Required
- Node.js 18+ (`node --version`)
- npm 9+ (`npm --version`)
- Supabase account
- Telegram bot token

### Optional
- Vercel account
- AI provider API keys (OpenAI, Claude, Gemini)

---

## 3. Environment Configuration

### Create `.env` file:

```bash
# Supabase Configuration
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key

# Server-side (for API functions)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# Telegram Bot (@Be3ko_bot)
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_ALLOWED_IDS=your_telegram_id

# API Security
APP_API_KEY=secure-random-key
TELEGRAM_WEBHOOK_SECRET=your-webhook-secret
```

---

## 4. Local Development Setup

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/b33ko.git
cd b33ko

# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at `http://localhost:5173`

---

## 5. Vercel Deployment

### One-click deploy:
```bash
npx vercel --token=$VERCEL_TOKEN --cwd=/home/suts/b33ko-hark --prod --confirm
```

### Manual deployment:
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
npx vercel --token=$VERCEL_TOKEN --prod
```

---

## 6. Supabase Integration

### Create Project:
1. Go to supabase.com
2. Create new project
3. Copy Project URL and API keys

### Required Tables:
```sql
CREATE TABLE agents (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL,
  status TEXT DEFAULT 'idle',
  model TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE tasks (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  prompt TEXT NOT NULL,
  status TEXT DEFAULT 'pending',
  agent_id UUID REFERENCES agents(id),
  result TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE memories (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  key TEXT,
  value JSONB,
  category TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 7. Telegram Bot Setup

### Create Bot:
1. Start @BotFather on Telegram
2. Send `/newbot`
3. Follow prompts
4. Save the token

### Set Webhook:
```bash
curl "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/setWebhook?url=https://your-vercel-url.com/api/telegram?webhook=1&secret=$TELEGRAM_WEBHOOK_SECRET"
```

### Allowed Users:
Set `TELEGRAM_ALLOWED_IDS` to your Telegram user ID (get from @userinfobot)

---

## 8. Testing

Build and verify:
```bash
npm run build
# Check dist/ folder exists
ls -la dist/
```

---

## 9. Troubleshooting

### Build fails:
```bash
rm -rf node_modules package-lock.json
npm install
npm run build
```

### Supabase connection fails:
- Check `.env` variables
- Verify Supabase project is active
- Check API keys in dashboard

### Telegram webhook fails:
- Verify bot token is correct
- Check webhook URL is accessible
- Confirm HTTPS (required by Telegram)

---

## Environment Variables Dashboard

| Variable | Location | Required |
|----------|----------|----------|
| VITE_SUPABASE_URL | Supabase → Settings → General | ✅ |
| VITE_SUPABASE_ANON_KEY | Supabase → Settings → API | ✅ |
| SUPABASE_SERVICE_ROLE_KEY | Supabase → Settings → API | ✅ |
| TELEGRAM_BOT_TOKEN | @BotFather → /newbot | ✅ |
| TELEGRAM_ALLOWED_IDS | Your Telegram ID | ✅ |
| APP_API_KEY | Generate random 32-char string | ✅ |

---

## Quick Start Commands

```bash
# Build and deploy in one line
VERCEL_TOKEN=your_token npm run build && npx vercel --token=$VERCEL_TOKEN --prod --confirm
```

---

## Contact

Support: B33KO Operations Team
Documentation: See docs/ folder
Issues: Create GitHub issue