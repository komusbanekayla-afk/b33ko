// B33KO post-deploy smoke test (live). NOT run automatically — needs a deployed
// URL and a signed-in Supabase access token or APP_API_KEY.
// Usage:
//   BASE_URL=https://<app>.vercel.app TOKEN=<supabase-access-token> node tests/smoke.mjs
//   BASE_URL=https://<app>.vercel.app API_KEY=<app-api-key> node tests/smoke.mjs
// Exits non-zero on any failure. Prints VERIFIED / FAILED per check.
const BASE = (process.env.BASE_URL || '').replace(/\/$/, '');
const TOKEN = process.env.TOKEN || '';
const API_KEY = process.env.API_KEY || '';
if (!BASE) { console.error('BASE_URL required'); process.exit(2); }
if (!TOKEN && !API_KEY) { console.error('TOKEN or API_KEY required'); process.exit(2); }

let failures = 0;
async function check(name, fn) {
  try { const note = await fn(); console.log(`VERIFIED  ${name}${note ? ' — ' + note : ''}`); }
  catch (e) { failures++; console.log(`FAILED    ${name} — ${e.message}`); }
}
function headers() {
  const h = { 'Content-Type': 'application/json' };
  if (TOKEN) h.Authorization = 'Bearer ' + TOKEN;
  if (API_KEY) h['X-API-Key'] = API_KEY;
  return h;
}
async function call(path, method = 'GET', body) {
  const r = await fetch(BASE + path, { method, headers: headers(), body: body ? JSON.stringify(body) : undefined });
  const t = await r.text();
  let j = {};
  try { j = JSON.parse(t); } catch { /* non-json */ }
  return { status: r.status, json: j, text: t.slice(0, 300) };
}

await check('health is public', async () => {
  const r = await fetch(BASE + '/api/health');
  if (!r.ok) throw new Error('http ' + r.status);
  const j = await r.json();
  if (!j.build) throw new Error('no build id');
  return j.build;
});
await check('unauthenticated /api/status denied', async () => {
  const r = await fetch(BASE + '/api/status');
  if (r.status !== 401 && r.status !== 403) throw new Error('expected 401/403, got ' + r.status);
  return 'default deny ok';
});
await check('authenticated /api/status returns live counts', async () => {
  const r = await call('/api/status');
  if (r.status !== 200) throw new Error('http ' + r.status + ' ' + r.text);
  if (typeof r.json.counts?.agents !== 'number') throw new Error('no counts');
  return `agents=${r.json.counts.agents} tasks=${r.json.counts.tasks}`;
});
await check('agents CRUD round-trip', async () => {
  const name = 'smoke-' + Date.now();
  const c = await call('/api/agents', 'POST', { name, kind: 'smoke' });
  if (c.status !== 201) throw new Error('create http ' + c.status + ' ' + c.text);
  const u = await call('/api/agents', 'PUT', { id: c.json.id, status: 'paused' });
  if (u.status !== 200 || u.json.status !== 'paused') throw new Error('update failed');
  const d = await call('/api/agents', 'DELETE', { id: c.json.id });
  if (d.status !== 200) throw new Error('delete http ' + d.status + ' ' + d.text);
  return 'create/update/delete ok';
});
await check('task lifecycle + approval enforcement', async () => {
  const c = await call('/api/tasks', 'POST', { title: 'smoke ' + Date.now() });
  if (c.status !== 201) throw new Error('create http ' + c.status);
  const id = c.json.id;
  const q = await call('/api/tasks', 'POST', { action: 'transition', id, to: 'queued' });
  if (q.status !== 200) throw new Error('queue http ' + q.status + ' ' + q.text);
  const bad = await call('/api/tasks', 'POST', { action: 'transition', id, to: 'done' });
  if (bad.status !== 409) throw new Error('expected 409 for queued->done, got ' + bad.status);
  await call('/api/tasks', 'DELETE', { id });
  return 'queued ok, invalid transition blocked (409)';
});
await check('settings refuse secrets', async () => {
  const r = await call('/api/settings', 'POST', { key: 'smoke_token', value: 'x' });
  if (r.status !== 400 && r.status !== 403) throw new Error('expected 400/403, got ' + r.status);
  return 'secret refused';
});
await check('telegram parse_test is mocked', async () => {
  const r = await call('/api/telegram', 'POST', { action: 'parse_test', text: '/status' });
  if (r.status !== 200 || r.json.mocked !== true) throw new Error('expected mocked parser');
  return JSON.stringify(r.json.parsed);
});
await check('worker tick runs', async () => {
  const r = await call('/api/worker', 'POST', { action: 'tick' });
  if (r.status !== 200 && r.status !== 403) throw new Error('http ' + r.status + ' ' + r.text);
  return r.status === 200 ? 'tick ok' : 'denied for role (expected for viewer)';
});

console.log(failures ? `\n${failures} check(s) FAILED` : '\nAll smoke checks passed.');
process.exit(failures ? 1 : 0);
