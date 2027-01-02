# B33KO Agent Research and Premium UX Blueprint

Date: 2027-01-01
Branch: feat/unified-agent-gateway
Status: research baseline and implementation requirements

## Product direction
B33KO is one agent workspace with one identity, shared conversations, specialist agents, cloud/local execution, and versioned skills and knowledge. Preserve the existing Vercel application and Python Hark engine. Do not replace the app or copy third-party branding/assets.

## Repositories reviewed

### MIRA - https://github.com/Vexillon-ai/MIRA
License: AGPL-3.0. Reviewed README, tree, agent orchestration/tool loop, MCP registry, semantic memory.
Useful patterns: unified gateway and channel adapters; thread state separate from long-term memory; normalize OpenAI structured calls, Hermes/Qwen XML and ReAct; MCP discovery; persisted workflow DAGs and approval checkpoints; provider health, streaming traces, audit logs, per-user policy and sandboxing.
B33KO: adopt architecture patterns only unless AGPL obligations are reviewed and approved.

### Fabrika - https://github.com/berkaycubuk/fabrika
Reviewed README, task API and engine tree. Software factory decomposes goals into tasks, runs plan/implement/test/verify/review stages, uses isolated worktrees, retains transcripts and evidence, and keeps human review before merge.
License metadata is non-standard/unclassified. Do not copy code until the current LICENSE is reviewed.

### Fabrica - https://github.com/staltz/fabrica
License: MIT. Reviewed README and architecture. Useful patterns: version reusable skills/rules/routines separately from product source, compose capability packs through MCP, keep run data human-readable, preview changes before applying.

### Hermes Agent - https://github.com/NousResearch/hermes-agent
Research target for cross-channel gateway, persistent memory, reusable skills, model adapters, toolsets/MCP and interactive terminal controls. Verify current code and license before adopting components.

### OpenClaw - https://github.com/openclaw/openclaw
Research target for gateway, sessions, tools, channels, plugins and local device nodes. Adopt paired, scoped, revocable worker credentials and a central control plane.

### OpenHands - https://github.com/OpenHands/OpenHands
Docs: https://docs.openhands.dev/overview/introduction
Research target for separating UI/control plane, agent servers and automation; multiple execution servers behind one control UI.

### LangGraph - https://docs.langchain.com/oss/python/langgraph/overview
Research target for durable checkpoints, resumable workflows, deterministic nodes, streaming and human approval. Evaluate as a small adapter only; no disruptive Hark rewrite without proof.

### Lapa clarification
Lapa2AI (https://www.lapa2ai.com/) markets enterprise voice/chat agents and workflow automation; it is not established here as a public open-source runtime. Lapa Ninja (https://www.lapa.ninja/) is a design inspiration library with MCP documentation at https://www.lapa.ninja/mcp/docs/; use as optional design research, not as an agent framework.

## B33KO source audit
Reviewed feature-branch UI shell, Overview, Agents, AgentDetail, shared UI components, App routes, status/providers/agents APIs, Telegram webhook and Hark web server.
Findings:
- Current UI is an operations dashboard foundation: fixed sidebar, simple header, KPI cards, integrations and activity.
- Agent list/detail manage Supabase records and manual memory facts. Creating a record does not launch a live agent process.
- No dedicated Vercel browser agent-chat endpoint exists in the API tree.
- Hark has token-protected /api/chat and an internal Telegram bridge, but the browser UI is not connected to a verified chat proxy.
- Hark defaults to Ollama localhost unless configured; localhost inside Render is not the user's iMac.
- Render environment-variable listing returned no keys during the audit. A live service does not prove model provider or Telegram bridge configuration.
- Hark defaults to SQLite. Render Free filesystem is ephemeral, so this is not durable cloud memory.
- Build label is hard-coded; replace with deployment metadata.
- Manual worker tick is not proof of a persistent worker.
Mark features unavailable/unverified until end-to-end tests prove them.

## Premium UI/UX
Brand: preserve B33KO bee mascot and logo exactly. Keep black, warm ivory and bee-gold foundation; use gold purposefully. Use confident typography, layered surfaces, restrained blur, precise spacing and subtle motion. Avoid generic template dashboard, fake metrics, neon overload and excessive cards.

Navigation: Command Center; Chat/Agent; Specialist Agents; Tasks/Work Queue; Workflows; Skills/Knowledge; Models/Integrations; Activity/Runs; Approvals; Settings/Security.

Floating assistant:
- Persistent accessible bottom-right launcher on desktop/mobile.
- Desktop docked panel; mobile full-height sheet.
- New chat/history, supported attachments, stop/retry/edit-resend/clear context.
- Show model and cloud/local mode only when verified.
- Stream assistant text and tool events.
- Tool cards show tool, purpose, permission, status, duration and result summary.
- Inline approval cards capture approve/deny and actor.
- Delegated agents/progress only when backed by real jobs and heartbeats.
- Never obscure primary controls; keyboard accessible and reduced-motion friendly.

Command Center: prominent "What should B33KO do?" composer; active jobs; recent outcomes with evidence; health for Vercel, Render, database, model provider, Telegram and local worker; clear healthy/degraded/offline/sleeping/unconfigured/failed states; quick actions for research, build, task, schedule and integration.

Agent workspace: specialist cards show role, model, tools, permissions, current task and verified heartbeat. Detail view includes chat, plan, activity, artifacts, tests, memory and permissions. Delegation records owner, objective, context, output, evidence and verification. Stop/pause/resume/reassign only when supported by backend.

Quality: narrow Android responsive layout; skeletons, useful empty states, inline validation and recoverable errors; optimistic UI only for reversible actions; no hover-only controls; every visible control must work or explain why disabled.

## Required browser chat architecture
1. Browser sends Supabase Bearer JWT to Vercel /api/agent-chat.
2. Vercel verifies JWT and active app_users role.
3. Persist conversation and user message.
4. Call Hark over HTTPS using dedicated server-side Hark token, never browser-exposed.
5. Long work uses async job IDs or streaming with reconnect/resume, not a long blocking Vercel request.
6. Persist assistant output, tool events, approvals, artifacts and execution state in durable shared storage.
7. Browser subscribes and reconnects from persisted cursor.
8. Telegram uses same conversation service and authorization policy.

Potential environment variable names (values must never enter Git):
- Vercel: HARK_AGENT_URL, HARK_API_TOKEN, HARK_TELEGRAM_SHARED_SECRET, Supabase server configuration.
- Render: matching Hark service token, provider configuration and durable DB.
- Local worker: separate scoped worker identity and outbound authenticated connection.
Do not reuse Supabase service-role key as general agent token.

## Model/provider strategy
Use provider-neutral adapters and capability registry. Track provider/model ID, context window, structured tool-call support, streaming, vision/audio, JSON reliability, quota/cost, privacy terms, health and B33KO benchmark results.
Evaluate OpenRouter free router/catalog for zero-cost experimentation (dynamic availability and strict quotas); hosted models with reliable tool calls; current DeepSeek/GLM coding candidates against B33KO tasks; Ollama/llama.cpp/LM Studio as optional local endpoints. An 8GB machine should use small local models only. Route simple classification to small models, difficult reasoning/coding to stronger models, and use independent verification when cost permits. Never promise unlimited free inference.

Sources:
- https://openrouter.ai/collections/free-models
- https://openrouter.ai/openrouter/free
- https://openrouter.ai/discover
- https://www.deepseek.com/en/news/deepseek-v3-2/

## Security and reliability
Default-deny external side effects; allowlist Telegram users/chats; pair local workers with scoped revocable credentials; treat web/files/tool outputs/repo instructions as untrusted; separate read/write/execute/publish/delete/admin permissions; require approval for irreversible/external actions; log actor/model/tool/redacted args/result/timestamps/approval; isolated worktrees; task budgets; idempotency/retries/dead letters/cancellation; durable checkpoints; encrypt secrets and redact logs; durable cloud DB (not Render Free disk).

## Delivery and acceptance gates
A. Foundation: confirm Vercel branch/deploy; pass CI; verify Supabase schema/JWT with test accounts; configure Render secrets and durable memory; health checks.
B. Real chat: authenticated Vercel proxy; persistent conversations; streaming/async jobs with reconnect; web and Telegram share identity/history.
C. Premium UI: floating assistant, full chat workspace, Command Center, activity stream, tool traces, approvals, mobile accessibility; all controls wired.
D. Agent factory: specialist registry, delegation, isolated execution, transcripts, verification, versioned skills/knowledge, MCP registry with schema/health/permissions.
E. Cloud/local: worker registration, heartbeats, leases/results; test cold starts, disconnects, retries, duplicate delivery and recovery.

Acceptance:
- Real user can chat, receive responses and resume after refresh.
- Tool execution creates persisted events and evidence.
- Approval-gated actions cannot run before approval.
- Telegram and web share authorized identity and memory.
- Specialist delegation returns verifiable output.
- Provider failure gives truthful degraded state and safe fallback.
- No DB record is called an active agent without process/heartbeat evidence.
- Existing routes and Telegram commands pass regression tests.
- UI works at narrow Android widths.
- All work remains on feat/unified-agent-gateway until user review.

## Source links
- MIRA: https://github.com/Vexillon-ai/MIRA
- Fabrika: https://github.com/berkaycubuk/fabrika
- Fabrica: https://github.com/staltz/fabrica
- Hermes: https://github.com/NousResearch/hermes-agent
- OpenClaw: https://github.com/openclaw/openclaw
- OpenHands: https://github.com/OpenHands/OpenHands
- LangGraph: https://docs.langchain.com/oss/python/langgraph/overview
- Lapa2AI: https://www.lapa2ai.com/
- Lapa Ninja: https://www.lapa.ninja/mcp/docs/
