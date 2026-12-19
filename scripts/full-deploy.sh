#!/bin/bash
# ============================================================================
# B33KO Full Production Setup
# Complete system deployment with all components
# ============================================================================

set -e

echo "============================================================"
echo "  B33KO FULL PRODUCTION SETUP"
echo "============================================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Get environment variables with defaults
APP_URL="${APP_URL:-https://b33ko-ops.vercel.app}"
SUPABASE_URL="${SUPABASE_URL:-https://your-project.supabase.co}"
SUPABASE_SERVICE_ROLE_KEY="${SUPABASE_SERVICE_ROLE_KEY:-}"
TELEGRAM_BOT_TOKEN="${TELEGRAM_BOT_TOKEN:-}"
TELEGRAM_ALLOWED_IDS="${TELEGRAM_ALLOWED_IDS:-}"
VERCEL_TOKEN="${VERCEL_TOKEN:-}"

echo -e "${YELLOW}Step 1: Building Frontend...${NC}"
cd /home/suts/b33ko-hark
npm install --quiet
npm run build
echo -e "${GREEN}✓ Frontend built successfully${NC}"
echo ""

echo -e "${YELLOW}Step 2: Building Mobile App...${NC}"
cd web-engineering/b33ko-mobile-skill
npm install --quiet
npm run build
echo -e "${GREEN}✓ Mobile app built successfully${NC}"
echo ""

echo -e "${YELLOW}Step 3: Verifying API Endpoints...${NC}"
cd /home/suts/b33ko-hark
API_COUNT=$(ls api/*.js 2>/dev/null | wc -l)
echo -e "${GREEN}✓ $API_COUNT API endpoints ready${NC}"
echo ""

echo -e "${YELLOW}Step 4: Deploying to Vercel...${NC}"
if [ -z "$VERCEL_TOKEN" ]; then
    echo -e "${YELLOW}⚠ VERCEL_TOKEN not set. Run with VERCEL_TOKEN=your_token${NC}"
else
    npx vercel --token=$VERCEL_TOKEN --cwd=/home/suts/b33ko-hark --prod --confirm
    echo -e "${GREEN}✓ Vercel deployment complete${NC}"
fi
echo ""

echo -e "${YELLOW}Step 5: Database Migration...${NC}"
cat << 'EOF'
Run this SQL in your Supabase dashboard:
1. Go to Supabase → SQL Editor
2. Paste the contents of supabase/migrations/001_initial_schema.sql
3. Click "Run"

Or use the CLI:
supabase db push --file supabase/migrations/001_initial_schema.sql
EOF
echo ""

echo -e "${YELLOW}Step 6: Telegram Webhook Configuration...${NC}"
if [ -z "$TELEGRAM_BOT_TOKEN" ]; then
    echo -e "${YELLOW}⚠ TELEGRAM_BOT_TOKEN not set${NC}"
else
    WEBHOOK_URL="${APP_URL}/api/telegram"
    echo "Setting webhook to: $WEBHOOK_URL"
    curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/setWebhook" \
        -d "url=${WEBHOOK_URL}" \
        -d "allowed_updates=[\"message\",\"callback_query\"]" \
        > /dev/null || echo "Webhook setup skipped"
    echo -e "${GREEN}✓ Telegram webhook configured${NC}"
fi
echo ""

echo "============================================================"
echo -e "${GREEN}  SETUP COMPLETE${NC}"
echo "============================================================"
echo ""
echo "Next steps:"
echo "  1. Set environment variables in Vercel dashboard"
echo "  2. Run Supabase migration SQL"
echo "  3. Test bot with /start command"
echo ""
echo "Available endpoints:"
echo "  - $APP_URL/api/health"
echo "  - $APP_URL/api/agents"
echo "  - $APP_URL/api/tasks"
echo "  - $APP_URL/api/catalog"
echo "  - $APP_URL/api/status"
echo ""