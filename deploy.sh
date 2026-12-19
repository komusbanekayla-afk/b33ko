#!/bin/bash
# Deploy script for b33ko mobile app
# Replace <<PLACEHOLDER>> values with your actual credentials

set -e

echo "=== B33KO Mobile App Deploy Script ==="
echo ""

# Step 1: Set up environment
echo "Step 1: Setting up environment variables..."

export VERCEL_TOKEN="<<YOUR_VERCEL_TOKEN>>"
export SUPABASE_URL="<<YOUR_SUPABASE_URL>>"
export SUPABASE_ANON_KEY="<<YOUR_SUPABASE_ANON_KEY>>"
export SUPABASE_SERVICE_ROLE_KEY="<<YOUR_SUPABASE_SERVICE_ROLE_KEY>>"
export TELEGRAM_BOT_TOKEN="<<YOUR_TELEGRAM_BOT_TOKEN>>"
export TELEGRAM_ALLOWED_IDS="<<YOUR_TELEGRAM_ALLOWED_IDS>>"
export APP_API_KEY="<<YOUR_APP_API_KEY>>"
export TELEGRAM_WEBHOOK_SECRET="<<YOUR_WEBHOOK_SECRET>>"

# Step 2: Build the app
echo "Step 2: Building the app..."
cd /home/suts/b33ko-hark/web-engineering/b33ko-mobile-skill

# Install dependencies (skip if already installed)
npm install --quiet

# Run build
npm run build

if [ $? -ne 0 ]; then
    echo "❌ Build failed!"
    exit 1
fi

echo "✅ Build successful!"
echo ""

# Step 3: Deploy to Vercel
echo "Step 3: Deploying to Vercel..."

# Install vercel CLI if not available
if ! command -v vercel &> /dev/null; then
    echo "Installing Vercel CLI..."
    npm install -g vercel
fi

# Deploy (first time - will ask for project name, or use --yes to accept defaults)
# For production deployment:
npx vercel --token=$VERCEL_TOKEN --prod --confirm

echo ""
echo "=== Deployment Complete ==="
echo ""

# Step 4: Set up Telegram webhook (run after deployment)
echo "Step 4: Set up Telegram webhook"
echo "Run the following command after deployment:"
echo ""
echo "curl \"https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/setWebhook?url=<YOUR_DEPLOYED_URL>/api/telegram?webhook=1&secret=$TELEGRAM_WEBHOOK_SECRET\""
echo ""

# Optional: Seed database
echo "=== Optional: Seed Database ==="
echo "To seed the database with baseline data, run:"
echo ""
echo "cd /home/suts/b33ko-hark && node scripts/seed.mjs"
echo ""