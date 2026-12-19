# Operations
Daily: Overview counts, dead-job triage, pending approvals (default deny).
Worker: no serverless daemon; cron POST /api/worker {tick} (deploy/vercel.example.json)
or dashboard Run tick. Leases auto-release; retries back off; dead-letter terminal.
Backups: create/download JSON (no secrets exist); restore (admin) touches only
agents/schedules/catalog/workflows/integrations/settings. Rollback via previous
Vercel deployment; BUILD_ID identifies builds. Roles: viewer/operator/admin.
