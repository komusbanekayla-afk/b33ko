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

export function readBody(req) {
  const b = req.body;
  if (!b) return {};
  if (typeof b === 'string') {
    try { return JSON.parse(b); } catch { return {}; }
  }
  return b;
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