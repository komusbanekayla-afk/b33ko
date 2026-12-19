// B33KO seed script: inserts baseline + reconciled catalog rows via Supabase REST.
// Usage: node scripts/seed.mjs   (reads SUPABASE_URL / ANON_KEY from .env)
import fs from 'fs';

const env = {};
for (const line of fs.readFileSync('.env', 'utf8').split('\n')) {
  const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
  if (m) env[m[1]] = m[2].trim().replace(/^["']|["']$/g, '');
}
const URL = env.NEXT_PUBLIC_SUPABASE_URL;
const KEY = env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
if (!URL || !KEY) { console.error('missing supabase env'); process.exit(1); }

async function insert(table, rows) {
  const r = await fetch(`${URL}/rest/v1/${table}`, {
    method: 'POST',
    headers: { apikey: KEY, Authorization: 'Bearer ' + KEY, 'Content-Type': 'application/json', Prefer: 'return=representation' },
    body: JSON.stringify(rows),
  });
  const t = await r.text();
  if (!r.ok) { console.error(`INSERT ${table} FAILED:`, r.status, t.slice(0, 500)); return null; }
  const j = JSON.parse(t);
  console.log(`INSERT ${table}: ok (${j.length} rows)`);
  return j;
}

const now = new Date().toISOString();

// 1. Agents (from reconciled Hark architecture: operator + specialists)
await insert('agents', [
  { name: 'b33ko-operator', kind: 'operator', provider: 'ollama', model: 'llama3.1', status: 'active', config: { role: 'chief-of-staff loop: perceive/plan/act/evaluate', source: 'hark-open agent/core.py (reconciled)' }, created_at: now, updated_at: now },
  { name: 'research-scout', kind: 'specialist', provider: 'unassigned', model: null, status: 'paused', config: { specialty: 'research', source: 'hark-open agent/subagents.py (reconciled)' }, created_at: now, updated_at: now },
  { name: 'code-smith', kind: 'specialist', provider: 'unassigned', model: null, status: 'paused', config: { specialty: 'code', source: 'hark-open agent/subagents.py (reconciled)' }, created_at: now, updated_at: now },
  { name: 'design-bee', kind: 'specialist', provider: 'unassigned', model: null, status: 'paused', config: { specialty: 'design', source: 'hark-open agent/subagents.py (reconciled)' }, created_at: now, updated_at: now },
]);

// 2. Integrations: all start 'unavailable' until a live probe passes. No secrets stored.
await insert('integrations', [
  { name: 'Local model (Ollama)', kind: 'provider', provider: 'ollama', mode: 'unavailable', config: { credential_env: 'OLLAMA_BASE_URL', note: 'OpenAI-compatible local endpoint; unconfigured until env set and probe passes' }, created_at: now, updated_at: now },
  { name: 'OpenRouter', kind: 'provider', provider: 'openrouter', mode: 'unavailable', config: { credential_env: 'OPENROUTER_API_KEY' }, created_at: now, updated_at: now },
  { name: 'Groq', kind: 'provider', provider: 'groq', mode: 'unavailable', config: { credential_env: 'GROQ_API_KEY' }, created_at: now, updated_at: now },
  { name: 'Gemini', kind: 'provider', provider: 'gemini', mode: 'unavailable', config: { credential_env: 'GEMINI_API_KEY' }, created_at: now, updated_at: now },
  { name: 'Cloudflare', kind: 'hosting', provider: 'cloudflare', mode: 'unavailable', config: { credential_env: 'CLOUDFLARE_API_TOKEN, CLOUDFLARE_ZONE_ID' }, created_at: now, updated_at: now },
  { name: 'Telegram @b33ko_bot', kind: 'channel', provider: 'telegram', mode: 'unavailable', config: { credential_env: 'TELEGRAM_BOT_TOKEN, TELEGRAM_ALLOWED_IDS', bot_username: '@b33ko_bot' }, created_at: now, updated_at: now },
]);

// 3. Workflows (from specialties concept)
await insert('workflows', [
  { name: 'Morning briefing', description: 'Collect reminders, check queue depth, draft a briefing note.', enabled: true, steps: [{ title: 'Gather open tasks', job_kind: 'note', payload: { note: 'briefing: list open tasks' } }, { title: 'Queue depth check', job_kind: 'note', payload: { note: 'briefing: queue depth' } }, { title: 'Draft briefing', job_kind: 'note', payload: { note: 'briefing draft' } }], created_at: now, updated_at: now },
  { name: 'Link check', description: 'Fetch a URL with the SSRF-guarded reader and record the outcome.', enabled: true, steps: [{ title: 'Fetch landing page', job_kind: 'web_fetch', payload: { url: 'https://example.com' } }], created_at: now, updated_at: now },
]);

// 4. Schedules (disabled by default; operator enables explicitly)
await insert('schedules', [
  { name: 'Hourly heartbeat note', interval_minutes: 60, task_template: { title: 'Heartbeat check', description: 'Scheduler heartbeat.', payload: { note: 'heartbeat' }, job_kind: 'note' }, enabled: false, next_run_at: new Date(Date.now() + 3600e3).toISOString(), created_at: now },
]);

// 5. Settings (non-secret only)
await insert('app_settings', [
  { key: 'active_provider', value: JSON.stringify('ollama'), updated_at: now },
  { key: 'brand', value: JSON.stringify({ name: 'B33KO', tagline: 'busy as a bee', city: 'Nairobi, Kenya' }), updated_at: now },
  { key: 'worker', value: JSON.stringify({ max_jobs_per_tick: 5, lease_seconds: 300 }), updated_at: now },
]);

// 6. Catalog: 103 reconciled entries from hark-open/catalog/catalog.json (PDF3 pp.43-52)
const catalog = JSON.parse(fs.readFileSync('seed_catalog.json', 'utf8'));
const rows = catalog.map((c) => ({ category: c.category, about: c.about, name: c.name, status: c.status, tool: c.tool, enabled: c.status === 'In v1.0', created_at: now }));
for (let i = 0; i < rows.length; i += 40) {
  await insert('catalog_items', rows.slice(i, i + 40));
}
console.log('SEED DONE. catalog total:', rows.length);
