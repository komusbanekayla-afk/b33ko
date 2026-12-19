# Recovery: real project state (18 Dec 2026)
New independent build `b33ko-ops-20261218-01`. Not the original dashboard/Python suite.
Preserved reference (untouched): https://b33ko-hark-open-preview-1f8w.arcada.app/ (HTTP 200, React SPA).
Inspected: PDF1 Hark suite 39pp (24 tools, 18 tests; Telegram/email/Playwright NOT live-run),
PDF2 Agent OS v1.0 24pp (ZIP b33ko-agent-os-v1.zip NOT supplied), PDF3 complete package 92pp
(gap audit G1..G36; catalog.json; plugins/examples.json), HTML audit report G1..G37
(b33ko-hark-suite.zip NOT present; 29 mock tests passed; live services NOT executed),
brand images (collage, logo, flyer; charles-tobiko.surge.sh; Nairobi).
Reconciled: 103/103 catalog entries, 17 categories (6 In v1.0, 11 Record only, 86 Blueprint),
6 tool mappings, 24+5 tools, 20 plugin templates, Telegram deeplinks + /yes /no approvals,
safety invariants (default-deny, allow-list, SSRF guard, no secrets in logs/downloads).
Missing: both ZIPs, preview source, TELEGRAM_BOT_TOKEN + allow-list, provider keys,
OLLAMA_BASE_URL, Cloudflare creds, APP_API_KEY, production hosting creds.
