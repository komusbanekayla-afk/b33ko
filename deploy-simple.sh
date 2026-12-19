# Vercel deployment command (replace <<TOKEN>>)
VERCEL_TOKEN="<<YOUR_VERCEL_TOKEN>>" && cd /home/suts/b33ko-hark/web-engineering/b33ko-mobile-skill && npm install && npm run build && npx vercel --token=$VERCEL_TOKEN --prod --confirm

# Set up Telegram webhook after deployment
# curl "https://api.telegram.org/bot<<YOUR_TOKEN>>/setWebhook?url=<YOUR_URL>/api/telegram?webhook=1&secret=<<YOUR_SECRET>>"

# Seed database (optional)
# cd /home/suts/b33ko-hark && node scripts/seed.mjs