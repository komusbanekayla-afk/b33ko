// B33KO Cloudflare Worker gateway - SCAFFOLD, flag-gated, NOT live-deployed.
// Features: Bearer auth, webhook secret header, allow-list, function-calling loop,
// long-read buffer, 4000-char plain ASCII splitting, sanitizer.
// Enable only with an explicit deployment decision + secrets in wrangler (never in code).
export interface Env {
  HARK_BACKEND: string;
  HARK_API_TOKEN: string;
  WEBHOOK_SECRET?: string;
  ALLOW_IDS?: string; // comma-separated numeric chat/user ids
  LLM_API_URL?: string;
  LLM_API_KEY?: string;
  LLM_MODEL?: string;
  ENABLED?: string;
}

const ALLOW = new Set(["/api/status", "/api/chat", "/api/approvals", "/api/approve",
  "/api/projects", "/api/jobs", "/api/catalog", "/api/settings"]);
const ASCII_CHUNK = 4000;

export function sanitizeAscii(input: string): string {
  // Strip asterisks-for-formatting runs and non-ASCII; keep newlines/tabs.
  let out = "";
  for (const ch of input.replace(/\*+/g, "")) {
    const code = ch.charCodeAt(0);
    out += (code >= 32 && code < 127) || ch === "\n" || ch === "\t" ? ch : "?";
  }
  return out;
}

export function splitAscii(text: string, size = ASCII_CHUNK): string[] {
  const clean = sanitizeAscii(text);
  const parts: string[] = [];
  for (let i = 0; i < Math.max(clean.length, 1); i += size) {
    parts.push(clean.slice(i, i + size));
  }
  return parts;
}

export function allowedIds(env: Env): Set<string> {
  return new Set((env.ALLOW_IDS || "").split(",").map((s) => s.trim()).filter(Boolean));
}

export class LongReadBuffer {
  private parts: string[] = [];
  push(chunk: string): void {
    this.parts.push(chunk);
  }
  take(maxChars: number): { text: string; cut: string } {
    const full = this.parts.join("");
    this.parts = [];
    if (full.length <= maxChars) return { text: full, cut: "none" };
    return {
      text: full.slice(0, maxChars),
      cut: `explicit: kept ${maxChars} of ${full.length} chars`,
    };
  }
}

async function llmLoop(env: Env, messages: { role: string; content: string }[],
    tools: unknown[]): Promise<string> {
  // Minimal function-calling loop against an OpenAI-compatible endpoint.
  if (!env.LLM_API_URL || !env.LLM_API_KEY) {
    return "unavailable: LLM_API_URL/LLM_API_KEY not configured.";
  }
  for (let step = 0; step < 6; step++) {
    const r = await fetch(env.LLM_API_URL + "/chat/completions", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: "Bearer " + env.LLM_API_KEY },
      body: JSON.stringify({ model: env.LLM_MODEL || "llama3.1", messages, tools, tool_choice: "auto" }),
    });
    if (!r.ok) return `provider error: HTTP ${r.status}`;
    const j = (await r.json()) as {
      choices?: { message?: { content?: string; tool_calls?: { id: string; function: { name: string; arguments: string } }[] } }[];
    };
    const msg = j.choices?.[0]?.message;
    if (!msg) return "provider error: empty reply";
    const calls = msg.tool_calls || [];
    if (!calls.length) return msg.content || "";
    // Tool results proxy back to the Hark backend tool runner.
    const results = [];
    for (const c of calls) {
      const pr = await fetch(env.HARK_BACKEND + "/api/tool", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + env.HARK_API_TOKEN },
        body: JSON.stringify({ name: c.function.name, args: JSON.parse(c.function.arguments || "{}") }),
      });
      results.push({ role: "tool" as const, tool_call_id: c.id, content: await pr.text() });
    }
    messages = [...messages, { role: "assistant", content: msg.content || "" } as never, ...results as never[]];
  }
  return "(Reached max worker steps.)";
}

export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    if (env.ENABLED !== "1") {
      return new Response("gateway disabled (flag-gated scaffold)", { status: 503 });
    }
    const url = new URL(req.url);
    // Telegram webhook path: secret header + allow-list enforced.
    if (url.pathname === "/tg/webhook") {
      if ((req.headers.get("X-Webhook-Secret") || "") !== (env.WEBHOOK_SECRET || "unset")) {
        return new Response("forbidden", { status: 403 });
      }
      const update = (await req.json().catch(() => ({}))) as {
        message?: { chat?: { id: number }; from?: { id: number }; text?: string };
      };
      const chat = String(update.message?.chat?.id || "");
      const from = String(update.message?.from?.id || "");
      const allow = allowedIds(env);
      if (!allow.has(chat) && !allow.has(from)) {
        return new Response("denied", { status: 403 });
      }
      return Response.json({ ok: true, note: "allow-listed; proxy to backend here" });
    }
    if (!ALLOW.has(url.pathname)) {
      return new Response("not found", { status: 404 });
    }
    if ((req.headers.get("Authorization") || "") !== "Bearer " + env.HARK_API_TOKEN) {
      return new Response("unauthorized", { status: 401 });
    }
    if (url.pathname === "/api/chat" && req.method === "POST") {
      const body = (await req.json().catch(() => ({}))) as { message?: string };
      const reply = await llmLoop(env, [{ role: "user", content: String(body.message || "") }], []);
      return Response.json({ reply, chunks: splitAscii(reply) });
    }
    const upstream = new URL(env.HARK_BACKEND + url.pathname + url.search);
    const init: RequestInit = { method: req.method, headers: { "Content-Type": "application/json" } };
    if (req.method !== "GET" && req.method !== "HEAD") init.body = await req.text();
    const r = await fetch(upstream.toString(), init);
    return new Response(await r.text(), {
      status: r.status,
      headers: { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" },
    });
  },
};
