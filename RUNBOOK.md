# RUNBOOK (operations, ASCII)
Start: cp .env.example .env (set HARK_API_TOKEN), ollama pull llama3.1,
  pip install -r requirements.txt, python main.py --serve (API),
  python main.py --telegram (gateway, needs token + allow-list).
Health: GET /api/status with token. Logs: stdout only, no secrets.
Queue: GET /api/jobs; stuck running older than lease -> restart runner; failed jobs
  retry 3x with backoff then stay failed; cancelled is manual.
Approvals: GET /api/approvals; POST /api/approve; Telegram inline buttons (120 s);
  unattended approvals fail closed (DENIED_NO_APPROVER) -> decide manually.
Backup: stop writer, copy data/memory.sqlite + workspace/ + data/objects/.
Restore: copy back, start, check /api/projects.
Incidents: revoke token (rotate HARK_API_TOKEN), disable plugin (set enabled=false),
  purge object (delete file), review approvals_audit table.
Upgrade: pull ZIP, diff .env.example, rerun ./run_all.sh, restart.
