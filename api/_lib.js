import supabase from './db-client.js';
export const BUILD_ID = 'b33ko-ops-20261219-01';
export const APP_NAME = 'B33KO Operations Platform';
export const ALLOWED_IDS = process.env.TELEGRAM_ALLOWED_IDS ? process.env.TELEGRAM_ALLOWED_IDS.split(',') : [];

const rateStore = new Map();
export function rateLimit(req, res) {
  const key = req.headers['x-forwarded-for'] || req.socket?.remoteAddress || 'anon';
  const now = Date.now();
  const windowStart = Math.floor(now / 60000);
  const storeKey = `${key}:${windowStart}`;
  const count = (rateStore.get(storeKey) || 0) + 1;
  rateStore.set(storeKey, count);
  if (count > 100) {
    res.status(429).json({ error: 'rate_limited', message: 'Too many requests' });
    return false;
  }
  return true;
}

export function cors(req, res) {
  const origin = req.headers?.origin;
  if (origin && /^https?:\/\//.test(origin)) {
    res.setHeader('Access-Control-Allow-Origin', origin);
  } else {
    res.setHeader('Access-Control-Allow-Origin', '*');
  }
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-API-Key, X-Telegram-Bot-Api-Secret-Token');
  res.setHeader('Vary', 'Origin');
}

export function ok(res, data, status = 200) {
  return res.status(status).json(data);
}

export function fail(res, status, code, message, extra = {}) {
  return res.status(status).json({ error: code, message, ...extra });
}

export function deny(res, ctx, action, resource) {
  return res.status(401).json({ error: 'unauthenticated', message: `Authentication required for ${action} on ${resource}` });
}

export const hasRole = (ctx, ...roles) => ctx.role && roles.includes(ctx.role);

export async function authContext(req) {
  const apiKey = req.headers['x-api-key'];
  const authHeader = req.headers.authorization || '';

  // Explicit server-to-server admin key. Never expose this value to browser code.
  if (process.env.SUPABASE_SERVICE_ROLE_KEY && apiKey === process.env.SUPABASE_SERVICE_ROLE_KEY) {
    return { ok: true, role: 'admin', email: 'service@b33ko.dev' };
  }

  // Browser sessions use Supabase access tokens (Bearer JWT), not the service key.
  if (!authHeader.startsWith('Bearer ')) return { ok: false, role: null, error: 'Unauthorized' };
  const token = authHeader.slice(7).trim();
  if (!token) return { ok: false, role: null, error: 'Unauthorized' };

  try {
    const { data: { user }, error } = await supabase.auth.getUser(token);
    if (error || !user) return { ok: false, role: null, error: 'Invalid or expired token' };
    const { data: appUser, error: appError } = await supabase
      .from('app_users').select('role,active,email').eq('auth_id', user.id).maybeSingle();
    if (appError) {
      console.error('App user lookup error:', appError);
      return { ok: false, role: null, error: 'User authorization lookup failed' };
    }
    if (!appUser || appUser.active === false) return { ok: false, role: null, error: 'User is not registered or is inactive' };
    return { ok: true, role: appUser.role || 'viewer', email: user.email || appUser.email, userId: user.id };
  } catch (error) {
    console.error('Authentication verification failed:', error && error.name ? error.name : 'Error');
    return { ok: false, role: null, error: 'Authentication verification failed' };
  }
}

export function readBody(req) {
  const b = req.body;
  if (!b) return {};
  if (typeof b === 'string') {
    try { return JSON.parse(b); } catch { return {}; }
  }
  return b;
}

// Validator
export const v = {
  str: (val, max = 1000) => (typeof val === 'string' ? val.slice(0, max) : null),
  optStr: (val, max = 1000) => (val != null ? v.str(val, max) : null),
  int: (val, min = -Infinity, max = Infinity) => {
    const n = Number(val);
    return Number.isInteger(n) && n >= min && n <= max ? n : undefined;
  },
  enum: (val, allowed) => allowed.includes(val) ? val : undefined,
  obj: (val) => (val && typeof val === 'object' && !Array.isArray(val) ? val : undefined),
};

// Audit log (console)
export async function audit(email, action, resource, success, details = {}) {
  if (email === 'user/b33ko') return; // Skip internal calls
  console.log(JSON.stringify({ time: new Date().toISOString(), email, action, resource, success, details }));
}

export async function activity(email, action, details = {}) {
  console.log(JSON.stringify({ time: new Date().toISOString(), email, action, details }));
}

// Telegram webhook secret validation
export function validateWebhook(req, res) {
  if (!process.env.TELEGRAM_WEBHOOK_SECRET) return true;
  const headerToken = req.headers['x-telegram-bot-api-secret-token'];
  return headerToken === process.env.TELEGRAM_WEBHOOK_SECRET;
}

// Telegram allowed user validation
export function validateTelegramUser(userId) {
  if (!ALLOWED_IDS.length) return true;
  return ALLOWED_IDS.includes(String(userId));
}