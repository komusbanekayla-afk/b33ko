import { cors, fail, ok, rateLimit, authContext } from './_lib.js';

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'POST') return fail(res, 405, 'method_not_allowed', 'Method not allowed');
  if (!rateLimit(req, res)) return;

  const ctx = await authContext(req);
  if (!ctx || ctx.error || !ctx.userId || !ctx.role) {
    return fail(res, 401, 'unauthenticated', 'A valid signed-in user is required.');
  }

  const message = typeof req.body?.message === 'string' ? req.body.message.trim().slice(0, 12000) : '';
  if (!message) return fail(res, 400, 'validation', 'Write a message first.');
  if (!process.env.HARK_AGENT_URL || !process.env.HARK_API_TOKEN) {
    return fail(res, 503, 'agent_not_configured', 'The B33KO agent service is not fully configured yet.');
  }

  try {
    const endpoint = new URL('/api/chat', process.env.HARK_AGENT_URL);
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'content-type': 'application/json',
        authorization: 'Bearer ' + process.env.HARK_API_TOKEN,
      },
      body: JSON.stringify({ message, project: 'web-' + ctx.userId }),
      signal: AbortSignal.timeout(45000),
    });
    const result = await response.json().catch(() => ({}));
    if (!response.ok || typeof result.reply !== 'string' || !result.reply.trim()) {
      console.error('Hark chat proxy failed:', response.status);
      return fail(res, 502, 'agent_unavailable', 'B33KO could not complete that message. Please try again.');
    }
    return ok(res, { reply: result.reply, project: result.project });
  } catch (error) {
    console.error('Hark chat proxy error:', error && error.name ? error.name : 'Error');
    return fail(res, 503, 'agent_unavailable', 'B33KO is temporarily unavailable. Please try again.');
  }
}
