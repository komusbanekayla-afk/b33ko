#!/bin/bash
# Production setup script for B33KO Ops

cd /home/suts/b33ko-hark

echo "=== B33KO Production Setup ==="

# Set environment variables (these will need to be added to Vercel dashboard)
export VITE_SUPABASE_URL="https://libcdnexywveanxdwfym.supabase.co"
export VITE_SUPABASE_ANON_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
export SUPABASE_SERVICE_ROLE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
export TELEGRAM_BOT_TOKEN="910466..."
export TELEGRAM_ALLOWED_IDS="6149515803"
export APP_URL="https://b33ko-ops.vercel.app"

echo "Environment configured locally"
echo ""
echo "=== Next Steps ==="
echo "1. Add these env vars to Vercel: npx vercel env add <KEY> <VALUE> <ENVIRONMENT>"
echo "2. Run SQL migration in Supabase"
echo "3. Set Telegram webhook"
echo ""
echo "Run 'source setup-production.sh' after Vercel env vars are set"
echo "Then: VERCEL_TOKEN=xxx npx vercel --prod --confirm"