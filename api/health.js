import { BUILD_ID, APP_NAME, cors, ok } from './_lib.js';

export default async function handler(req, res) {
  cors(req, res);
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });
  
  // Return basic status without requiring database
  return ok(res, { 
    status: 'ok', 
    service: 'b33ko-ops', 
    app: APP_NAME, 
    build: BUILD_ID, 
    db: 'not_configured',
    db_latency_ms: 0,
    time: new Date().toISOString() 
  });
}