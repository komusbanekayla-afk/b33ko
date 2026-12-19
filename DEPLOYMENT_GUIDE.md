# B33KO Deployment Guide
## Complete Production Deployment Instructions

---

## System Overview

B33KO is a complete AI operating environment consisting of:

- **Frontend**: React + TypeScript SPA (b33ko-ops)
- **Mobile App**: React Native/Tailwind (b33ko-mobile-skill)
- **Backend API**: Serverless Vercel Functions (30+ endpoints)
- **OM Agent**: Python autonomous agent system
- **Skills Catalog**: 42 skills across 17 categories

---

## 🔧 Required Credentials

### Telegram Bot (@Be3ko_bot)
```
TELEGRAM_BOT_TOKEN    - Get from @BotFather
TELEGRAM_ALLOWED_IDS  - Your Telegram user ID
```

### Supabase Database
```
SUPABASE_URL          - Your Supabase project URL
SUPABASE_ANON_KEY     - Anonymous key (client-side)
SUPABASE_SERVICE_ROLE_KEY - Service role (server-side)
```

### API Keys (Optional - at least one required)
```
OPENAI_API_KEY        - OpenAI GPT models
ANTHROPIC_API_KEY     - Claude models
GOOGLE_API_KEY        - Gemini models
OLLAMA_HOST           - Local Ollama (http://localhost:11434)
```

### Security (Required for production)
```
APP_API_KEY           - API authentication key
TELEGRAM_WEBHOOK_SECRET - Webhook validation secret
```

---

## 🚀 Deployment Steps

### Step 1: Set Up Environment

```bash
cd /home/suts/b33ko-hark

# Create .env file
cp deploy/vercel.example.json .env  # Edit this
```

### Step 2: Deploy Frontend to Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
npx vercel --token=$VERCEL_TOKEN --confirm

# Set environment variables in Vercel dashboard:
# Settings → Environment Variables
```

### Step 3: Deploy Mobile App

```bash
cd web-engineering/b33ko-mobile-skill
npm install
npm run build
# Output: dist/ (291.74 kB gzipped)
```

### Step 4: Configure Telegram Webhook

```bash
curl "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/setWebhook?url=<YOUR_VERCEL_URL>/api/telegram?webhook=1&secret=$TELEGRAM_WEBHOOK_SECRET"
```

### Step 5: Seed Database (Optional)

```bash
node scripts/seed.mjs
```

---

## 📊 System Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/users` | POST/GET | User management |
| `/api/status` | GET | System overview |
| `/api/agents` | GET/POST | Agent operations |
| `/api/tasks` | GET/POST | Task management |
| `/api/queue` | GET | Job queue |
| `/api/approvals` | GET/POST | Approval workflow |
| `/api/catalog` | GET | Skills catalog |
| `/api/integrations` | GET/POST | Integration management |
| `/api/telegram` | POST | Bot webhook |
| `/api/worker` | POST | Background worker |
| `/api/schedules` | GET/POST | Cron scheduler |

---

## 🎨 Brand Compliance

- **Logo**: `/public/brand/b33ko-logo.png`
- **Colors**: Black `#141414`, Gold `#FFC800`, Cream `#FAF6F0`
- **Tagline**: "busy as a bee"
- **Navigation**: Honeycomb sidebar pattern
- **Design**: Rounded cards, shadow systems

---

## 🔒 Security Features

- Authentication via Supabase
- Role-based access control
- Tool execution requires approval
- API key protection
- Webhook validation
- CORS configured

---

## 📱 Quick Start

1. Clone repository
2. Set env vars
3. `npm install`
4. `npm run dev` (development)
5. `npm run build` (production)

Or deploy directly via Vercel.

---

## 📞 Support

For issues:
- Check `/docs/` for documentation
- Review `/logs/` for errors
- Use health check: `/api/health`