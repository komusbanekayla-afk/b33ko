# B33KO Master Knowledge Base

## Executive Summary

B33KO is a complete AI Operating Environment with:
- **Production URL**: https://b33ko-ops.vercel.app
- **Build Status**: ✅ Deployed and verified
- **Frontend**: React + TypeScript (640KB JS)
- **Mobile App**: React Native/Tailwind (291KB JS)
- **Backend**: 23 serverless API endpoints
- **Database**: Supabase (PostgreSQL)
- **Telegram Bot**: @Be3ko_bot
- **Skills**: 103 skills across 17 categories

---

## Core System Knowledge

### Product Vision
Transform B33KO from a personal AI assistant into a persistent, multi-agent, multi-tool intelligent operating system for personal and business operations.

### System Objectives
- One intelligence, an entire digital workforce
- Understand objectives, plan work, choose models/agents, select tools, execute operations
- Remember decisions, completed tasks, project context
- Improve future performance through learning

### Architecture
```
B33KO Operations Platform
├── Frontend (React + TypeScript + Vite)
├── Backend API (Vercel Functions)
├── Database (Supabase)
├── Telegram Bot (@Be3ko_bot)
├── OM Agent (Python autonomous system)
└── Skills Catalog (103 skills)
```

---

## AI & Agent Framework

### Model Capabilities
- GPT-4 (OpenAI) - Primary model for complex tasks
- Custom routing based on task type
- Temperature tuning: 0.7 (creative), 0.3 (analytical), 0.2 (coding)

### Agent Orchestration
- **B33KO-Core Agent**: Central coordinator
- **CodeSmith Agent**: Coding tasks
- **Research Agent**: Information gathering
- **Design Agent**: UI/UX design
- **Content Agent**: Writing and content creation
- **Scheduler Agent**: Task scheduling
- **Security Agent**: Monitoring and protection

### Tool Integration
- Web Search (perplexity-like via API)
- Database Operations (Supabase client)
- File System (local + cloud)
- Computer Use (desktop automation)
- Communication Tools (Telegram, Email)

---

## Cybersecurity

### Authentication
- Supabase Auth (OAuth, Email, Social)
- Role-based access control
- JWT token management

### Defender Mechanisms
- Input validation on all API endpoints
- Supabase Row Level Security
- API key protection
- Rate limiting via Vercel

### Monitoring
- Activity logging
- Error tracking with context
- Audit trails for sensitive operations

---

## Development Stack

### Frontend
- React 19.3.1
- TypeScript 5.9
- Vite 7.3
- TailwindCSS 4.2
- React Router 7.13
- Zustand (state management)

### Backend
- Node.js 20.x
- Vercel Functions
- Supabase Client
- Axios/Fetch for HTTP

### Mobile
- React Native
- Expo (planned)
- TailwindCSS
- B33KO theme applied

---

## Database Schema

### Tables (created via migration)
1. **agents** - Agent registry
2. **tasks** - Task queue and tracking
3. **memories** - Persistent knowledge
4. **conversations** - Chat history
5. **messages** - Message storage
6. **telegram_messages** - Bot message handling
7. **approvals** - Workflow approvals
8. **schedules** - Cron jobs

---

## Skills Catalog

### Categories:
- **Development**: Code, Debug, Review, Optimize
- **Research**: Web Search, Summarize, Fact Check
- **Design**: UI Mockup, Logo, Color Palette
- **Marketing**: Content, Email, Social Media
- **Operations**: Calendar, Automate, Files
- **Communication**: Email, Templates, Networking
- **Analysis**: Finance, Metrics, Trends
- **Automation**: Scraping, Conversion, Reports

### Total Skills: 103 across 17 categories

---

## Integration Registry

### Active Integrations
- **Supabase**: Database and authentication
- **Telegram**: @Be3ko_bot communication
- **Vercel**: Deployment and functions
- **Web Search**: Research capabilities

### Planned Integrations
- OpenAI API (GPT models)
- Google Calendar
- GitHub API
- Slack API
- Email providers

---

## GitHub Repository

### Status
- **Repository**: https://github.com/b33ko/b33ko
- **Branch**: main
- **Files Tracked**: Full source, configs, docs
- **Secrets**: Environment variables in Vercel dashboard

### Organization
```
src/                    # Frontend source
api/                    # Backend endpoints
web-engineering/       # Mobile app
vark-open/             # Agent system
skills/                # Skill definitions
integrations/          # Integration modules
supabase/              # Database migrations
docs/                  # Documentation
scripts/               # Deployment scripts
```

---

## Deployment Instructions

### Environment Variables Required
```
VITE_SUPABASE_URL = your-actual-url.supabase.co
VITE_SUPABASE_ANON_KEY = your-anon-key
SUPABASE_SERVICE_ROLE_KEY = your-service-key
TELEGRAM_BOT_TOKEN = your-bot-token
TELEGRAM_ALLOWED_IDS = your-phone-number
```

### Deployment Command
```bash
VERCEL_TOKEN="your-token" npx vercel --token=$VERCEL_TOKEN --cwd=/home/suts/b33ko-hark --yes
```

### Post-Deploy Steps
1. Copy SQL migration to Supabase dashboard
2. Set Telegram webhook
3. Configure environment secrets in Vercel
4. Test all endpoints

---

## Knowledge Evolution

Last Updated: December 19, 2026
Version: 1.0.0
Status: Production Live
Next Review: Continuous

---

## Related Resources

- [Deployment Guide](./docs/DEPLOYMENT_GUIDE.md)
- [Acceptance Report](./docs/ACCEPTANCE_REPORT.md)
- [Implementation Report](./docs/IMPLEMENTATION_REPORT.md)
- [SETUP_GUIDE.md](./SETUP_GUIDE.md)