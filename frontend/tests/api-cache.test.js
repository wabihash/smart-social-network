import assert from 'node:assert/strict';
import test from 'node:test';

// Fake fetch that counts calls and answers every GET with a fresh number.
let calls = [];
globalThis.fetch = async (url, options = {}) => {
  calls.push(`${options.method || 'GET'} ${url.replace(/^https?:\/\/[^/]+/, '')}`);
  return { ok: true, status: 200, json: async () => ({ call: calls.length, items: [] }) };
};
const api = await import('../src/api.js');

test('a screen opened twice reads from memory the second time', async () => {
  calls = []; api.clearCache();
  const first = await api.friends(1);
  const second = await api.friends(1);
  assert.deepEqual(second, first);
  assert.deepEqual(calls, ['GET /users/1/friends']);
});

test('any change empties the memory, so the next read is fresh', async () => {
  calls = []; api.clearCache();
  await api.friends(1);
  await api.addFriend(1, 8);
  await api.friends(1);
  assert.deepEqual(calls, ['GET /users/1/friends', 'POST /users/1/friends/8', 'GET /users/1/friends']);
});

test('the benchmark is never cached', async () => {
  calls = []; api.clearCache();
  await api.runBenchmark([100]);
  await api.runBenchmark([100]);
  assert.equal(calls.length, 2);
  await api.runFriendsBenchmark();
  await api.runFriendsBenchmark();
  assert.deepEqual(calls.slice(2), ['GET /benchmark/friends', 'GET /benchmark/friends']);
});
