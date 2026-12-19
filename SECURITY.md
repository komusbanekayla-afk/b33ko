# SECURITY (policy, ASCII)
Default-deny all external side effects: email, payments, deletion, posts,
publishing, external-side-effect plugins. Approvers: interactive CLI (/yes),
Telegram inline buttons, dashboard Approve. TTL 600 s, timeout = deny.
Never auto-approve: unattended, cron, nested runs -> DENIED_NO_APPROVER.
Confinement: workspace + symlink checks; commands allow-listed, no shell;
SSRF guard + redirect rechecks; sandbox timeout/mem/CPU + scrubbed env.
Secrets: env-only, never in code/prompts/logs/exports; redact() + repo scan.
Web: localhost bind default, token on /api, CORS origin gate, CSP headers.
Media: workspace-confined, 10 MB cap; OCR/Whisper absent -> clear notices.
Review: run test_security.py + edge_probe.py before every release.
