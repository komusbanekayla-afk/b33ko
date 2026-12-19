// B33KO unit tests — pure validation + parser logic (no network, no DB).
// Run: node --test tests/validators.test.mjs
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

// Mirrors api/_lib.js validators exactly. Any change to _lib must update these.
const v = {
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

const SECRET_KEY_RE = /(secret|token|password|passwd|api[_-]?key|authorization|bearer|private[_-]?key|webhook[_-]?secret)/i;
function containsSecretKey(obj) {
  if (!obj || typeof obj !== 'object') return null;
  for (const k of Object.keys(obj)) if (SECRET_KEY_RE.test(k)) return k;
  return null;
}

// Mirrors api/telegram.js parseCommand exactly.
function parseCommand(text) {
  const t = (text || '').trim();
  if (!t.startsWith('/')) return { command: 'message', arg: t.slice(0, 2000) };
  const [cmd, ...rest] = t.slice(1).split(/\s+/);
  const arg = rest.join(' ').slice(0, 2000);
  const known = ['start', 'help', 'status', 'tasks', 'task', 'approvals', 'yes', 'no'];
  if (!known.includes(cmd)) return { command: 'unknown', arg: cmd };
  return { command: cmd, arg };
}

// Mirrors api/tasks.js transitions.
const TRANSITIONS = { draft: ['queued', 'cancelled'], queued: ['running', 'cancelled', 'draft'], running: ['needs_approval', 'done', 'failed', 'cancelled'], needs_approval: ['done', 'failed', 'cancelled', 'running'], failed: ['queued', 'cancelled'], cancelled: ['draft'], done: [] };

describe('validators', () => {
  it('str requires non-empty string and truncates', () => {
    assert.equal(v.str('  hi  '), 'hi');
    assert.equal(v.str(''), null);
    assert.equal(v.str('   '), null);
    assert.equal(v.str(42), null);
    assert.equal(v.str('abcdef', 3), 'abc');
  });
  it('optStr distinguishes null/undefined', () => {
    assert.equal(v.optStr(null), null);
    assert.equal(v.optStr(''), null);
    assert.equal(v.optStr(42), undefined);
    assert.equal(v.optStr(' x '), 'x');
  });
  it('enum only allows listed values', () => {
    assert.equal(v.enum('a', ['a', 'b']), 'a');
    assert.equal(v.enum('z', ['a', 'b']), undefined);
  });
  it('int enforces integer ranges', () => {
    assert.equal(v.int('5', 1, 10), 5);
    assert.equal(v.int(5.5, 1, 10), undefined);
    assert.equal(v.int(0, 1, 10), undefined);
    assert.equal(v.int('xx', 1, 10), undefined);
  });
  it('obj rejects arrays and primitives', () => {
    assert.deepEqual(v.obj({ a: 1 }), { a: 1 });
    assert.equal(v.obj([1]), undefined);
    assert.equal(v.obj('x'), undefined);
    assert.equal(v.obj(null), undefined);
  });
  it('urlHttp allows http/https without credentials only', () => {
    assert.ok(v.urlHttp('https://example.com/a'));
    assert.equal(v.urlHttp('file:///etc/passwd'), undefined);
    assert.equal(v.urlHttp('https://user:pass@example.com'), undefined);
    assert.equal(v.urlHttp('not a url'), undefined);
    assert.equal(v.urlHttp('javascript:alert(1)'), undefined);
  });
});

describe('secret guards', () => {
  it('detects secret-like keys', () => {
    assert.equal(containsSecretKey({ name: 'x' }), null);
    assert.equal(containsSecretKey({ api_key: 'x' }), 'api_key');
    assert.equal(containsSecretKey({ TELEGRAM_BOT_TOKEN: 'x' }), 'TELEGRAM_BOT_TOKEN');
    assert.equal(containsSecretKey({ webhook_secret: 'x' }), 'webhook_secret');
    assert.equal(containsSecretKey(null), null);
  });
});

describe('telegram parser', () => {
  it('parses known commands', () => {
    assert.deepEqual(parseCommand('/status'), { command: 'status', arg: '' });
    assert.deepEqual(parseCommand('/task buy milk'), { command: 'task', arg: 'buy milk' });
    assert.deepEqual(parseCommand('/start godmode'), { command: 'start', arg: 'godmode' });
  });
  it('treats plain text as message and unknown slash as unknown', () => {
    assert.equal(parseCommand('hello').command, 'message');
    assert.deepEqual(parseCommand('/frobnicate'), { command: 'unknown', arg: 'frobnicate' });
    assert.equal(parseCommand('').command, 'message');
  });
});

describe('task lifecycle', () => {
  it('done is terminal; needs_approval cannot return to queued directly', () => {
    assert.deepEqual(TRANSITIONS.done, []);
    assert.ok(!TRANSITIONS.needs_approval.includes('queued'));
    assert.ok(TRANSITIONS.running.includes('needs_approval'));
    assert.ok(TRANSITIONS.draft.includes('queued'));
  });
});
