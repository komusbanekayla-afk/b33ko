import supabase from './db-client.js';

export const BUILD_ID = 'b33ko-ops-20261218-01';
export const APP_NAME = 'B33KO Operations Platform';

export function cors(req, res) {
  const origin = req.headers?.origin;
  if (origin && /^https?:\/\//.test(origin)) {
    res.setHeader('Access-Control-Allow-Origin', origin);
  } else {
    res.setHeader('Access-Control-Allow-Origin', '*');
  }
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-API-Key');
  res.setHeader('Vary', 'Origin');
}

export function ok(res, data, status = 200) {
  return res.status(status).json(data);
}

export function fail(res, status, code, message, extra = {}) {
  return res.status(status).json({ error: code, message, ...extra });
}

export function readBody(req) {
  const b = req.body;
  if (!b) return {};
  if (typeof b === 'string') {
    try { return JSON.parse(b); } catch { return {}; }
  }
  return b;
}

const buckets = new Map();
const RATE_WINDOW_MS = 60_000;
const RATE_MAX = 120;
export function rateLimit(req, res) {
  const ip = (req.headers?.['x-forwarded-for'] || req.socket?.remoteAddress || 'unknown').toString().split(',')[0].trim();
  const now = Date.now();
  let b = buckets.get(ip);
  if (!b || now > b.reset) b = { count: 0, reset: now + RATE_WINDOW_MS };
  b.count += 1;
  buckets.set(ip, b);
  res.setHeader('X-RateLimit-Limit', String(RATE_MAX));
  res.setHeader('X-RateLimit-Remaining', String(Math.max(0, RATE_MAX - b.count)));
  if (b.count > RATE_MAX) {
    audit('anonymous:' + ip, 'rate_limited', 'api', false, { ip }).catch(() => {});
    fail(res, 429, 'rate_limited', 'Too many requests. Slow down and retry.');
    return false;
  }
  return true;
}

export async function authContext(req) {
  const apiKey = req.headers?.['x-api-key'];
  const expected = process.env.APP_API_KEY || '';
  if (apiKey && expected && apiKey === expected) {
    return { method: 'api_key', role: 'admin', email: 'automation@b33ko.local', authId: 'api-key' };
  }
  const auth = req.headers?.authorization || '';
  const token = auth.startsWith('Bearer ') ? auth.slice(7) : null;
  if (!token) return { error: 'missing_credentials' };
  const { data, error } = await supabase.auth.getUser(token);
  if (error || !data?.user) return { error: 'invalid_token' };
  const u = data.user;
  const { data: row } = await supabase.from('app_users').select('*').eq('auth_id', u.id).maybeSingle();
  if (!row) {
    const { count } = await supabase.from('app_users').select('id', { count: 'exact', head: true });
    if ((count ?? 0) === 0) {
      const { data: created } = await supabase.from('app_users').insert({
        auth_id: u.id, email: u.email || 'unknown', display_name: (u.email || 'admin').split('@')[0], role: 'admin', active: true,
      }).select().single();
      await audit(u.email || u.id, 'user.bootstrap_admin', 'app_users', true, {});
      return { method: 'jwt', role: 'admin', email: u.email, authId: u.id, userRow: created };
    }
    return { method: 'jwt', role: null, email: u.email, authId: u.id, userRow: null, unregistered: true };
  }
  if (!row.active) return { error: 'account_disabled' };
  return { method: 'jwt', role: row.role, email: row.email, authId: u.id, userRow: row };
}

export function hasRole(ctx, ...roles) {
  return !!ctx?.role && roles.includes(ctx.role);
}

export function deny(res, ctx, action, resource) {
  audit(ctx?.email || 'anonymous', action, resource, false, { reason: ctx?.error || 'forbidden' }).catch(() => {});
  if (ctx?.error === 'missing_credentials' || ctx?.error === 'invalid_token') {
    return fail(res, 401, 'unauthorized', 'Authentication required.');
  }
  return fail(res, 403, 'forbidden', 'Default deny: insufficient role for this action.');
}

export async function audit(actor, action, resource, allowed, details = {}) {
  try {
    await supabase.from('audit_logs').insert({ actor: String(actor).slice(0, 200), action, resource, allowed: !!allowed, details: sanitize(details) });
  } catch { /* audit must never break the request */ }
}

export async function activity(actor, action, entity_type, entity_id, details = {}) {
  try {
    await supabase.from('activity_logs').insert({
      actor: String(actor).slice(0, 200), action, entity_type,
      entity_id: entity_id == null ? null : String(entity_id).slice(0, 100),
      details: sanitize(details),
    });
  } catch { /* activity must never break the request */ }
}

const SECRET_KEY_RE = /(secret|token|password|passwd|api[_-]?key|authorization|bearer|private[_-]?key|webhook[_-]?secret)/i;
export function sanitize(value, depth = 0) {
  if (depth > 6) return '[truncated]';
  if (Array.isArray(value)) return value.map((vv) => sanitize(vv, depth + 1));
  if (value && typeof value === 'object') {
    const out = {};
    for (const [k, vv] of Object.entries(value)) {
      out[k] = SECRET_KEY_RE.test(k) ? '[REDACTED]' : sanitize(vv, depth + 1);
    }
    return out;
  }
  if (typeof value === 'string' && value.length > 4000) return value.slice(0, 4000) + '...[truncated]';
  return value;
}

export function containsSecretKey(obj) {
  if (!obj || typeof obj !== 'object') return null;
  for (const k of Object.keys(obj)) {
    if (SECRET_KEY_RE.test(k)) return k;
  }
  return null;
}

export const v = {
  str(x, max = 2000) {
    if (typeof x !== 'string') return null;
    const t = x.trim();
    if (!t) return null;
    return t.slice(0, max);
  },
  optStr(x, max = 2000) {
    if (x == null || x === '') return null;
    if (typeof x !== 'string') return undefined;
    return x.trim().slice(0, max);
  },
  enum(x, list) { return list.includes(x) ? x : undefined; },
  int(x, min, max) {
    const n = Number(x);
    if (!Number.isInteger(n) || n < min || n > max) return undefined;
    return n;
  },
  obj(x) { return x && typeof x === 'object' && !Array.isArray(x) ? x : undefined; },
  urlHttp(x) {
    if (typeof x !== 'string') return undefined;
    try {
      const u = new URL(x.trim());
      if (u.protocol !== 'http:' && u.protocol !== 'https:') return undefined;
      if (u.username || u.password) return undefined;
      return u.toString().slice(0, 2000);
    } catch { return undefined; }
  },
};
