import supabase from './db-client.js';
import { cors, ok, fail, rateLimit, readBody, v, ALLOWED_IDS } from './_lib.js';

const CATALOG_ITEMS = [
  { id: 1, name: 'agent-registry', category: 'agents', about: 'Agent roster and metadata', status: 'In v1.0', tool: 'supabase' },
  { id: 2, name: 'task-queue', category: 'tasks', about: 'Task execution and monitoring', status: 'In v1.0', tool: 'supabase' },
  { id: 3, name: 'memories', category: 'memory', about: 'Persistent knowledge storage', status: 'In v1.0', tool: 'supabase' },
  { id: 4, name: 'telegram-webhook', category: 'integrations', about: 'Telegram bot webhook handler', status: 'In v1.0', tool: 'api' },
  { id: 5, name: 'health-check', category: 'diagnostics', about: 'API health monitoring', status: 'In v1.0', tool: 'api' },
];

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (!rateLimit(req, res)) return;

  // Fail closed - require authentication for write, open read for catalog
  const authHeader = req.headers.authorization;

  if (req.method === 'GET') {
    // Read access - open but should be authenticated
    const { q, category, status, limit } = req.query;
    let items = CATALOG_ITEMS;
    if (q) items = items.filter(i => i.name.toLowerCase().includes(String(q).toLowerCase()));
    if (category) items = items.filter(i => i.category === category);
    if (status) items = items.filter(i => i.status === status);
    return ok(res, items.slice(0, Math.min(Number(limit) || 500, 1000)));
  }

  // Write operations require admin
  const apiKey = req.headers['x-api-key'];
  if (process.env.SUPABASE_SERVICE_ROLE_KEY && apiKey === process.env.SUPABASE_SERVICE_ROLE_KEY) {
    const body = readBody(req);
    if (req.method === 'POST') {
      const name = v.str(body.name, 200);
      const category = v.str(body.category, 120);
      if (!name || !category) return fail(res, 400, 'validation', 'name and category are required.');
      return ok(res, { id: Date.now(), name, category, about: v.optStr(body.about, 500), status: 'Blueprint', tool: 'custom' }, 201);
    }
    return fail(res, 405, 'method_not_allowed', 'Method not allowed');
  }

  // No auth - deny write access
  return fail(res, 401, 'unauthenticated', 'Authentication required');
}