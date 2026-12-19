#!/bin/bash
# ============================================================================
# B33KO Full Setup Script
# Complete deployment with database and webhook configuration
# ============================================================================

set -e

echo "============================================================"
echo "  B33KO FULL SETUP - DATABASE + WEBHOOK"
echo "============================================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Get environment variables
SUPABASE_URL="${SUPABASE_URL:-https://your-project.supabase.co}"
SUPABASE_ANON_KEY="${SUPABASE_ANON_KEY:-your-key}"
SUPABASE_SERVICE_ROLE_KEY="${SUPABASE_SERVICE_ROLE_KEY:-your-role-key}"
TELEGRAM_BOT_TOKEN="${TELEGRAM_BOT_TOKEN:-your-token}"
TELEGRAM_ALLOWED_IDS="${TELEGRAM_ALLOWED_IDS:-your-id}"
APP_URL="${APP_URL:-https://your-app.vercel.app}"

echo -e "${YELLOW}Step 1: Setting up Supabase database...${NC}"

# Database schema SQL
cat > /tmp/b33ko_schema.sql << 'EOSQL'
-- B33KO Database Schema
create extension if not exists "uuid-ossp";

-- Tables
create table if not exists agents (
  id uuid primary key default uuid_generate_v4(),
  name text not null,
  status text default 'idle',
  model text,
  config jsonb,
  created_at timestamp default now()
);

create table if not exists tasks (
  id uuid primary key default uuid_generate_v4(),
  title text not null,
  status text default 'pending',
  agent_id uuid references agents(id),
  result jsonb,
  created_at timestamp default now()
);

create table if not exists memories (
  id uuid primary key default uuid_generate_v4(),
  key text not null unique,
  value jsonb,
  category text,
  created_at timestamp default now()
);

-- Insert default data
insert into agents (name, status, model) values
  ('b33ko-core', 'idle', 'gpt-4'),
  ('b33ko-research', 'idle', 'gpt-4')
on conflict do nothing;
EOSQL

echo -e "${GREEN}✓ Schema prepared${NC}"
echo ""

echo -e "${YELLOW}Step 2: Configuring Telegram webhook...${NC}"

WEBHOOK_URL="${APP_URL}/api/telegram"
WEBHOOK_SECRET="${APP_URL}/api/telegram/secret"

echo "Setting webhook to: $WEBHOOK_URL"

# Set webhook
curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/setWebhook" \
  -d "url=${WEBHOOK_URL}" \
  -d "allowed_updates=[\"message\",\"callback_query\",\"message Edited\"]" \
  > /tmp/webhook_response.json

echo -e "${GREEN}✓ Webhook configured${NC}"
echo ""

echo -e "${YELLOW}Step 3: Database initialization...${NC}"
echo "Run this SQL in your Supabase dashboard:"
echo ""
cat /tmp/b33ko_schema.sql
echo ""

echo -e "${GREEN}✓ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "  1. Copy the SQL above to Supabase SQL Editor → Run"
echo "  2. Verify webhook with: curl https://api.telegram.org/bot\$TOKEN/getWebhookInfo"
echo "  3. Test bot with /start command