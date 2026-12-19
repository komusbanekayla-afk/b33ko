# API reference
Auth: Bearer <supabase JWT> or X-API-Key: <APP_API_KEY>. Errors {error,message}.
GET /api/health (public); GET /api/status; CRUD /api/agents; CRUD /api/agent-memory;
CRUD /api/tasks (+transition|request_approval); CRUD /api/queue (+requeue|cancel);
POST /api/worker {tick}; CRUD /api/schedules; CRUD /api/catalog; CRUD /api/workflows (+run);
GET /api/activity; GET /api/audit; CRUD /api/integrations (+probe); GET/POST /api/providers;
GET/POST /api/approvals (request|decide); GET/POST /api/diagnostics; /api/users (?me=1,
register, role); CRUD /api/settings (secrets refused); /api/backups (create|restore|download);
GET/POST /api/telegram (parse_test MOCKED|send); POST /api/telegram?webhook=1&secret=...
