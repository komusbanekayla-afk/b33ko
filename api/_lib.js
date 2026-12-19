export const BUILD_ID = 'b33ko-ops-20261218-01';
export const APP_NAME = 'B33KO Operations Platform';
export const ALLOWED_IDS = process.env.TELEGRAM_ALLOWED_IDS ? process.env.TELEGRAM_ALLOWED_IDS.split(',') : [];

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

// Rate limiting
const rateStore = new Map();
export function rateLimit(req, res) {
  const key = req.headers['x-forwarded-for'] || req.socket?.remoteAddress || 'anon';
  const now = Date.now();
  const windowStart = Math.floor(now / 60000);
  const storeKey = `${key}:${windowStart}`;
  const count = (rateStore.get(storeKey) || 0) + 1;
  rateStore.set(storeKey, count);
  if (count > 100) {
    fail(res, 429, 'rate_limited', 'Too many requests');
    return false;
  }
  return true;
}

// Auth context - simplified for offline mode
export async function authContext(req) {
  const apiKey = req.headers['x-api-key'];
  const authHeader = req.headers.authorization;
  
  // In dev/offline mode, accept any request with valid API key or from allowed domain
  const isDev = process.env.VERCEL === undefined || process.env.NODE_ENV === 'development';
  const origin = req.headers?.origin || '';
  const isAllowedOrigin = ALLOWED_IDS.length > 0 && (origin.includes('b33ko') || ALLOWED_IDS.some(id => origin.includes(id)));
  
  if (isDev || isAllowedOrigin) {
    return { ok: true, role: 'admin', email: 'dev@b33ko.dev' };
  }
  
  if (apiKey === process.env.API_KEY) {
    return { ok: true, role: 'admin', email: 'api@b33ko.dev' };
  }
  
  return { ok: false, role: null, error: 'Unauthorized' };
}

export function deny(res, ctx, action, resource) {
  return fail(res, 403, 'access_denied', `Access denied for ${action} on ${resource}`, { context: ctx });
}

export const hasRole = (ctx, ...roles) => ctx.role && roles.includes(ctx.role);

// Validator
export const v = {
  str: (val, max = 1000) => (typeof val === 'string' ? val.slice(0, max) : null),
  optStr: (val, max = 1000) => (val != null ? v.str(val, max) : null),
  int: (val, min = -Infinity, max = Infinity) => {
    const n = Number(val);
    return Number.isInteger(n) && n >= min && n <= max ? n : undefined;
  },
  enum: (val, allowed) => allowed.includes(val) ? val : undefined,
};

// Audit log (console in offline mode)
export async function audit(email, action, resource, success, details = {}) {
  console.log(JSON.stringify({ time: new Date().toISOString(), email, action, resource, success, details }));
}

export async function activity(email, action, details = {}) {
  console.log(JSON.stringify({ time: new Date().toISOString(), email, action, details }));
}