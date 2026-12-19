# Hark Open (B33KO x Hark Open)

Self-hosted personal AI agent: CLI, dashboard API, Telegram gateway.
Bot: @b33ko_bot. Default backend: http://127.0.0.1:8787 (token auth on /api/*).

## Quick start
```
cp .env.example .env        # set HARK_API_TOKEN (required for /api)
ollama pull llama3.1
pip install -r requirements.txt
python main.py              # CLI
python main.py --serve      # dashboard API (open ../b33ko-site/app.html)
python main.py --telegram   # gateway (needs TELEGRAM_BOT_TOKEN + TELEGRAM_ALLOWED_IDS)
python -m unittest discover -s tests   # all tests, no network/model needed
```

## Telegram / BotFather setup
1. Talk to @BotFather: /newbot, name it, copy the token into TELEGRAM_BOT_TOKEN.
2. Get your numeric id (e.g. @userinfobot); set TELEGRAM_ALLOWED_IDS=123456.
3. Optional: /setcommands with start, help, status, tasks, task, approvals, yes, no, project.
4. Deep links: https://t.me/b33ko_bot?start=godmode (also github, cron, skydive, files, home).
5. Run `python main.py --telegram`. The gateway refuses to start without an allow-list.
6. In groups: /project <name> keeps a persistent thread; forum topics are answered in-thread;
   inline Approve/Deny buttons decide pending approvals (120 s timeout = deny).

## Safety model
Default-deny approvals for messages, email, payments, deletion, posts, publishing,
plugin tools. Unattended/nested runs never approve. Workspace-confined files/commands
(allow-list, no shell). SSRF-guarded fetch with redirect re-checks. Sandboxed code
with timeout/memory/CPU limits and scrubbed env. No secrets in code, prompts or logs.
Flag-gated (off by default): payments, Slack/SMS, Google OAuth, image gen, object
store, publishing, cloudflare worker gateway, Google sign-in.

## Honesty labels
In v1.0 = real tool + test. Record only = tracked, not executed. Blueprint = planned.
Sample = design placeholder. The UI says Live only with a connected backend.
