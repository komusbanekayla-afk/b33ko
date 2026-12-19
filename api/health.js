import { BUILD_ID, APP_NAME, cors, ok, fail } from './_lib.js';
import supabase from './db-client.js';

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });

  // Check if credentials are configured
  if (!process.env.SUPABASE_URL && !process.env.VITE_SUPABASE_URL) {
    if (process.env.NODE_ENV === 'production') {
      return res.status(503).json({ error: 'service_unavailable', message: 'Database credentials not configured' });
    }
    return ok(res, {
      status: 'degraded',
      service: 'b33ko-ops',
      app: APP_NAME,
      build: BUILD_ID,
      db: 'not_configured',
      db_latency_ms: 0,
      time: new Date().toISOString()
    });
  }

  let db = 'unknown';
  const t0 = Date.now();

  try {
    const { error } = await supabase.from('app_settings').select('id', { head: true, count: 'exact' });
    db = error ? 'error' : 'ok';
  } catch (e) {
    db = 'error';
  }

  const dbLatency = Date.now() - t0;

  // In production, DB must be configured and healthy
  if (db !== 'ok') {
    if (process.env.NODE_ENV === 'production') {
      return res.status(503).json({ error: 'service_unavailable', message: 'Database not available' });
    }
  }

  return ok(res, {
    status: db === 'ok' ? 'ok' : 'degraded',
    service: 'b33ko-ops',
    app: APP_NAME,
    build: BUILD_ID,
    db,
    db_latency_ms: dbLatency,
    time: new Date().toISOString()
  });
}
