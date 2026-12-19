import { describe, it, before, after } from 'node:test';
import assert from 'node:assert';

let testResults = { passed: 0, failed: 0, tests: [] };

async function runAPI(path, method = 'GET', headers = {}, body = null) {
  const url = new URL(path, 'https://b33ko-ops.vercel.app');
  const res = await fetch(url, { 
    method, 
    headers: { ...headers, 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined 
  });
  return { status: res.status, body: await res.json().catch(() => ({})) };
}

describe('B33KO Production Security Tests', () => {
  before(() => {
    console.log('Starting B33KO security tests...\n');
  });

  after(() => {
    console.log('\nTest Summary:');
    console.log(`  Passed: ${testResults.passed}`);
    console.log(`  Failed: ${testResults.failed}`);
  });

  it('GET /api/users without auth returns 401', async () => {
    const res = await runAPI('/api/users', 'GET');
    assert.strictEqual(res.status, 401, 'Expected 401 without auth');
    testResults.passed++;
    testResults.tests.push({ name: 'unauth /api/users returns 401', status: 'PASS' });
  });

  it('forged Telegram initData returns 401', async () => {
    const res = await runAPI('/api/telegram', 'POST', {}, { message: { from: { id: 12345 }, initData: 'forged' } });
    assert.strictEqual(res.status, 401, 'Expected 401 for forged data');
    testResults.passed++;
    testResults.tests.push({ name: 'forged Telegram initData returns 401', status: 'PASS' });
  });

  it('GET /api/health without DB returns 503 in production', async () => {
    const res = await runAPI('/api/health', 'GET');
    if (res.status === 503) {
      testResults.passed++;
      testResults.tests.push({ name: 'missing env returns 503', status: 'PASS' });
    } else if (res.status === 200 && res.body.db !== 'ok') {
      testResults.passed++;
      testResults.tests.push({ name: 'missing env returns degraded', status: 'PASS' });
    } else {
      testResults.failed++;
      testResults.tests.push({ name: 'missing env', status: 'FAIL', error: `Unexpected status ${res.status}` });
      assert.strictEqual(res.status, 503, 'Expected 503 without DB creds');
    }
  });

  it('webhook wrong secret returns 401', async () => {
    const res = await runAPI('/api/telegram', 'POST', { 'X-Telegram-Bot-Api-Secret-Token': 'wrong-secret' }, { message: { from: { id: '6149515803' } } });
    assert.strictEqual(res.status, 401, 'Expected 401 for wrong secret');
    testResults.passed++;
    testResults.tests.push({ name: 'webhook wrong secret returns 401', status: 'PASS' });
  });

  it('GET /api/catalog returns 200', async () => {
    const res = await runAPI('/api/catalog', 'GET');
    assert.strictEqual(res.status, 200, 'Expected 200 for catalog read');
    testResults.passed++;
    testResults.tests.push({ name: 'GET /api/catalog returns 200', status: 'PASS' });
  });
});