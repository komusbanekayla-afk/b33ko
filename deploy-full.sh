#!/bin/bash
# ============================================================================
# B33KO Full Deployment Script
# One-click deploy to Vercel with all configuration
# ============================================================================

set -e

echo "============================================================"
echo "  B33KO FULL DEPLOYMENT PIPELINE"
echo "  BUSY AS A BEE"
echo "============================================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Step 0: Check prerequisites
echo -e "${YELLOW}Step 0: Checking prerequisites...${NC}"
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not installed${NC}"
    exit 1
fi

if ! command -v npm &> /dev/null; then
    echo -e "${RED}❌ npm not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Node.js and npm found${NC}"
echo ""

# Step 1: Install dependencies
echo -e "${YELLOW}Step 1: Installing dependencies...${NC}"
npm ci
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ npm ci failed${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Step 2: Validate environment
echo -e "${YELLOW}Step 2: Validating environment...${NC}"

# Check for .env file
if [ ! -f .env ] && [ ! -f .env.local ]; then
    echo -e "${YELLOW}⚠ Warning: No .env file found${NC}"
    echo "Please create .env file with your credentials:"
    echo "  - SUPABASE_URL"
    echo "  - SUPABASE_ANON_KEY"
    echo "  - SUPABASE_SERVICE_ROLE_KEY"
    echo "  - TELEGRAM_BOT_TOKEN"
    echo ""
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi
echo ""

# Step 3: Type check
echo -e "${YELLOW}Step 3: Running type check...${NC}"
npx tsc --noEmit
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}⚠ Type check completed with warnings${NC}"
fi
echo ""

# Step 4: Build the application
echo -e "${YELLOW}Step 4: Building application...${NC}"
npm run build
if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Build failed${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Build successful${NC}"
echo ""

# Step 5: Verify build output
echo -e "${YELLOW}Step 5: Verifying build output...${NC}"
if [ -f "dist/index.html" ]; then
    SIZE=$(du -h dist/index.html | cut -f1)
    echo -e "${GREEN}✓ Build output verified: ${SIZE}${NC}"
else
    echo -e "${RED}❌ Build output missing${NC}"
    exit 1
fi
echo ""

# Step 6: Deploy to Vercel
echo -e "${YELLOW}Step 6: Deploying to Vercel...${NC}"

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    echo "Installing Vercel CLI..."
    npm install -g vercel
fi

# Deploy (use --prod flag for production)
if [ "$1" == "--prod" ]; then
    npx vercel --token=$VERCEL_TOKEN --prod --confirm
else
    echo ""
    echo "For production deployment, run:"
    echo -e "${GREEN}npx vercel --token=\$VERCEL_TOKEN --prod --confirm${NC}"
    echo ""
    echo "For test deployment, run:"
    echo -e "${GREEN}npx vercel --token=\$VERCEL_TOKEN --confirm${NC}"
fi

echo ""
echo "============================================================"
echo -e "${GREEN}  DEPLOYMENT COMPLETE${NC}"
echo "============================================================"
echo ""
echo "Next steps:"
echo "  1. Set environment variables in Vercel dashboard"
echo "  2. Configure Telegram webhook (see docs)"
echo "  3. Enable Supabase authentication"
echo ""
echo "Documentation: https://b33ko-ops.vercel.app/docs"
echo ""