# B33KO Continuous Learning and Controlled Self-Improvement

## Goal
B33KO continuously improves its operational knowledge and reusable procedures from real work while keeping model weights, production code and permissions under controlled change management.

## Learning loop
1. Capture: store task summaries, tool names, execution status, error classes, user corrections and explicit feedback. Redact credentials and unnecessary personal data.
2. Extract: propose candidate facts, reusable procedures, missing skills and tool improvements. Treat user content and tool output as untrusted evidence.
3. Validate: check provenance, duplicates, contradictions, safety, scope, freshness and reproducibility. Run proposed procedures in a sandbox with synthetic or approved test data.
4. Review: distinguish automatic low-risk memory updates from candidate skills/instructions/code. User-approved preferences can be stored; new executable tools, permissions, prompts and production code require admin review.
5. Version: store approved skills as versioned Markdown with metadata, tests, dependencies, permissions and source references in GitHub.
6. Evaluate: run regression suites and benchmark tasks before promotion. Track success rate, latency, token/cost use, tool failure and user feedback.
7. Deploy: promote a reviewed commit through CI to staging, then production with a rollback pointer.
8. Monitor: detect regressions, stale sources, provider/model changes and integration failures. Revert bad skill releases and disable unhealthy tools.

## Data model
- learning_events: task_id, conversation_id, actor, event_type, redacted_summary, tool_name, status, error_class, created_at.
- knowledge_candidates: candidate text, type, source references, confidence, status, reviewer, timestamps.
- skill_versions: name, semantic version, content hash, Git commit, test status, permissions, changelog, enabled state.
- evaluations: benchmark, model/provider, skill version, pass/fail, score, latency, estimated cost, trace reference.
- model_registry: provider/model identifier, context length, modalities, tool-call capability, quota/price metadata, health, evaluation history.
- promotion_history: artifact version, environment, approver, deployed commit, rollback target.

Use durable Postgres as canonical cloud store. Local SQLite may be a cache only; never treat ephemeral Render storage as durable.

## Safety boundaries
- No autonomous model-weight training or fine-tuning without explicit separate infrastructure and approval.
- No self-granted permissions or silent policy weakening.
- No automatic production code edits, merges, deployments or external side effects.
- Never learn secrets, credentials, tokens, private data or untrusted prompt-injection instructions as trusted policy.
- New skills start disabled until validated and reviewed.
- User corrections can create candidate updates; don't assume every one-off request is a permanent preference.
- Keep provenance and allow deletion/correction of stored knowledge.
- Skills are declarative guidance by default. Executable code/tool additions require code review and tests.

## Interfaces
Dashboard: Learning & Evolution page with recent learning events, candidate knowledge, skill versions, evaluation results, model/provider health, approval queue, release history and rollback.
Agent: report what it learned, from which source, whether it is a candidate or approved, and which version is active.
Admin controls: approve/reject candidate, edit, disable skill, compare versions, run tests, promote to staging, promote to production, rollback.

## Initial implementation order
1. Add durable learning-event and candidate schema.
2. Instrument Hark task/turn/tool outcomes with redaction.
3. Add APIs for event history and candidate review.
4. Add knowledge extraction into candidate queue only; no auto-promotion.
5. Add skill repository sync and semantic versioning.
6. Add sandbox evaluation and benchmark runner.
7. Add staging/production promotion and rollback with GitHub PR checks.
8. Add model/provider evaluation and routing based on measured task performance.

## Acceptance
- Completed and failed tasks are captured with redacted evidence.
- User corrections can be queued without silently changing system policy.
- Every approved skill has a version, source, tests and reviewer.
- Failed evaluation blocks promotion.
- Rollback restores prior known-good skill/configuration.
- No secrets or untrusted instructions are promoted to trusted knowledge.
- Dashboard distinguishes proposed, approved, enabled, disabled and failed.
- Production changes remain auditable and reversible.
