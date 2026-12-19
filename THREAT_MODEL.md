# THREAT MODEL (B33KO x Hark Open, ASCII)
Trust boundaries: chat/Telegram, web pages, files, plugin servers, dashboard browser.
Assets: allow-listed chats, workspace files, SQLite memory, API token, provider keys.
Threats + mitigations:
- T1 Prompt injection via web/file/email/plugin content -> UNTRUSTED framing,
  system-prompt rule, tool-only action. Tested: test_security.py.
- T2 SSRF via fetch/redirect/DNS rebinding -> netsafe validate + recheck each hop,
  public-IP only, byte caps. Tested: SSRFTest.
- T3 Path traversal/symlink escape -> security.confine, resolve + symlink walk.
  Tested: TraversalTest.
- T4 Shell injection via commands -> allow-list, no shell, metachar rejection.
  Tested: command policy tests.
- T5 Unauthorized /api access -> Bearer token on every route, 401 default, CORS gate.
  Tested: AuthTest + live smoke.
- T6 Approval bypass (nested/unattended/remote) -> DENIED_NO_APPROVER fail-closed,
  local-manifest-only policy, audit trail. Tested: DeniedNoApproverTest.
- T7 Secret leakage into logs/prompts/exports -> redact(), scrubbed sandbox env,
  secrets scan in CI. Tested: SecretsScanTest.
- T8 Oversized/malformed input crashes -> 1 MB JSON cap, 400s, chunking with cut
  disclosure. Tested: edge_probe.py.
- T9 Stale approvals acted on late -> TTL expiry + audit. Tested: ApprovalsTest.
- T10 Malicious MCP server -> initialize-first enforcement, version header,
  session id, local policy override. Tested: McpSessionTest.
Out of scope: host OS hardening, TLS termination (reverse proxy), provider-side abuse.
