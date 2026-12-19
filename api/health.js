import supabase from './db-client.js';
import { BUILD_ID, APP_NAME, cors, ok } from './_lib.js';

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });
  let db = 'unknown';
  const t0 = Date.now();
  try {
    const { error } = await supabase.from('app_settings').select('id', { head: true, count: 'exact' });
    db = error ? 'error' : 'ok';
  } catch { db = 'error'; }
  return ok(res, { status: db === 'ok' ? 'ok' : 'degraded', service: 'b33ko-ops', app: APP_NAME, build: BUILD_ID, db, db_latency_ms: Date.now() - t0, time: new Date().toISOString() });
}
