# B33KO delivery status

Last updated: 2027-01-01
Working branch: feat/unified-agent-gateway
Production branches and deployments: unchanged by this work session.

This document is the source of truth. "Implemented" means code exists in this branch; it does not imply staging or production verification.

## Implemented (code present; verification still required)
- Existing Vite/React dashboard and authenticated API client.
- Existing Python Hark agent runtime, tool registry, memory, approval gate and model-provider client.
- Internal Teams page and route; department role records can be created through the existing agent API.
- Telegram allowlist management UI code (list/add/enable/disable/remove) using the existing API route.
- Research specifications for OSINT, continuous learning, secrets/self-build, internal teams, Google/browser and notifications.
- Floating assistant UI and agent-chat route exist in the repository.

## In Progress
- Validate the Teams and Telegram UI against the actual API schemas and role policies.
- Reconcile Telegram webhook allowlist enforcement with the database-backed allowlist.
- Implement durable orchestration, task graph, delegation, retries, cancellation and trace propagation.
- Implement secure secret storage and provider configuration.
- Implement durable notification queue and delivery receipts.
- Implement learning event capture, evaluation, promotion and rollback.
- Implement Google OAuth and isolated browser execution.
- Implement OSINT connectors and evidence workspace.
- Premium UI/UX and accessibility verification.

## Blocked
- Live model execution cannot be verified until the Hark service has a supported provider configured and its health endpoint is reachable.
- Google integration cannot be verified until OAuth client ID/secret, redirect URI and consent configuration are supplied.
- Staging deployment cannot be verified until Vercel preview/staging project configuration and Render service branch/configuration are confirmed.
- Persistent shared state cannot be verified until the actual Supabase migrations are applied and connectivity is checked.
- External notification delivery cannot be verified without the chosen Telegram/email provider configuration.

## Not Started / Not evidenced as complete
- Production-grade encrypted secrets vault with scoped retrieval, rotation and audit.
- Sandboxed, resource-limited, egress-controlled browser worker.
- Full OSINT connector implementations and case evidence provenance.
- Cross-team end-to-end delegation with seven working departments.
- Durable event queue with deduplication and retry guarantees.
- Google Gmail/Drive/Calendar OAuth flows, refresh, revocation and per-user isolation.
- Self-build pipeline that produces tested draft PRs with provenance and approval gates.
- Enforced coverage thresholds and complete security scanning in CI.
- Staging end-to-end demo evidence for all integrations and departments.

## Verification observations
- Repository workflow currently runs frontend security tests, TypeScript, build, Python unittest discovery and mobile build.
- Workflow push trigger currently targets main/master; feature branch CI depends on an open PR targeting one of those branches. Production deployment job is gated to master pushes.
- Hark web API defaults to 127.0.0.1:8787 and requires HARK_API_TOKEN for /api routes. Internal Telegram bridge uses HARK_TELEGRAM_SHARED_SECRET.
- Hark LLM defaults to Ollama localhost unless provider configuration is supplied; a cloud container's localhost is not the user's local machine.
- Agent approval defaults to deny. Preserve this behaviour.
- Existing audit/activity helpers log to console; durable audit storage is not yet evidenced.
- Teams page provisioning uses provider=unassigned, so records must not be reported as running agents.

## Release policy
- Work only on feat/unified-agent-gateway.
- No merge, production deployment, paid provisioning, external messages, or third-party account mutation without explicit approval.
- Do not mark a capability operational until integration tests and staging evidence prove it.
