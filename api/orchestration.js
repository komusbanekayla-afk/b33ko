import { cors, fail, ok, rateLimit, authContext } from './_lib.js';

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (!rateLimit(req, res)) return;
  const ctx = await authContext(req);
  if (!ctx || ctx.error || !ctx.userId || !ctx.role) {
    return fail(res, 401, 'unauthenticated', 'A valid signed-in user is required.');
  }
  if (!process.env.HARK_AGENT_URL || !process.env.HARK_API_TOKEN) {
    return fail(res, 503, 'agent_not_configured', 'The orchestration service is not configured.');
  }
  const taskId = typeof req.query?.id === 'string' ? req.query.id : '';
  const action = typeof req.query?.action === 'string' ? req.query.action : '';
  const method = req.method;
  if (method === 'POST' && !['admin','operator'].includes(ctx.role)) {
    return fail(res, 403, 'forbidden', 'Operator role required to submit or run tasks.');
  }
  if (method === 'DELETE' && ctx.role !== 'admin') {
    return fail(res, 403, 'forbidden', 'Administrator role required.');
  }
  let path = '/api/tasks';
  if (taskId) path += '/' + encodeURIComponent(taskId);
  if (action) path += '/' + encodeURIComponent(action);
  try {
    const response = await fetch(new URL(path, process.env.HARK_AGENT_URL), {
      method: method === 'DELETE' ? 'POST' : method,
      headers: {
        'content-type': 'application/json',
        authorization: 'Bearer ' + process.env.HARK_API_TOKEN,
      },
      body: method === 'POST' ? JSON.stringify({ ...(req.body || {}), owner: ctx.userId }) : undefined,
      signal: AbortSignal.timeout(30000),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) return fail(res, response.status, 'orchestration_error', data.error || 'Orchestration request failed.');
    return ok(res, data);
  } catch (error) {
    console.error('orchestration proxy failed:', error?.name || 'Error');
    return fail(res, 503, 'orchestration_unavailable', 'Orchestration service unavailable.');
  }
}
