#!/bin/bash
# B33KO/Hark Open - Kenya Marketing Mode
# Run this to start the agent with marketing-focused defaults

set -e

cd /home/suts/b33ko-hark

# Activate virtual environment
source .venv/bin/activate

# Set up environment for Kenya marketing operations
export HARK_API_TOKEN="kenya-marketing-token-$(date +%s)"
export LLM_MODEL="qwen3:1.7b"
export LLM_BASE_URL="http://localhost:11434/v1"
export TELEGRAM_BOT_TOKEN="${TELEGRAM_BOT_TOKEN:-}"  # Get from @BotFather
export TELEGRAM_ALLOWED_IDS="${TELEGRAM_ALLOWED_IDS:-123456789}"
export HARK_PLAIN_ASCII="1"  # Plain ASCII output for reliability
export CHECK_INTERVAL_MINUTES="60"

echo "=========================================="
echo "B33KO/Hark Open - Kenya Marketing Mode"
echo "=========================================="
echo ""
echo "API Token: $HARK_API_TOKEN"
echo "LLM Model: $LLM_MODEL"
echo ""
echo "To access the dashboard: open ../b33ko-site/app.html"
echo "To use CLI: python3 hark-open/main.py"
echo ""
echo "Commands available:"
echo "  /tools          - List available tools"
echo "  /memory         - View stored facts"
echo "  /project <n>    - Create/load a project thread"
echo "  /team <goal>    - Delegate to subagents"
echo "  /quit           - Exit"
echo ""

# Run the agent
exec python3 hark-open/main.py