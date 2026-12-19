# API REFERENCE (hark-open backend, 127.0.0.1:8787)
Auth: Authorization: Bearer <HARK_API_TOKEN> on every /api route. Else 401.
- GET /api/status -> {ok, provider_chain, ascii, pending_approvals, safety, limits}
- GET /api/plugins -> {tools[], warnings[]} (empty tools + warning when unconfigured)
- GET /api/catalog -> {items[103]} (status in In v1.0|Record only|Blueprint)
- GET /api/projects -> {projects[]} (name, summary, created, updated)
- GET /api/approvals -> {pending[{id, tool, args, by}]}
- GET /api/jobs -> {jobs[]} (queued|running|waiting_approval + priority)
- POST /api/chat {message, project?} -> {reply, project}
- POST /api/approve {id, ok} -> {ok} | 404 unknown
- POST /api/settings {plain_ascii?} -> {ascii}
- POST /api/auth/google {id_token} -> 403 when flag-gated; verified email/sub when on
Errors: {error} with 400 validation, 401 auth, 403 gated, 404 unknown, 503 unconfigured.
Limits: JSON body <= 1 MB; tool results <= 8000 chars; history 40; fetch 1.5 MB.
