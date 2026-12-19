import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { currentUser, people } from '../src/data.js';

test('the sample graph recommends friend-of-friend candidates by shared friends', () => {
  const direct = new Set(currentUser.friends);
  const candidateIds = new Set(currentUser.friends.flatMap(friendId => people.find(person => person.id === friendId).friends));
  const ranked = [...candidateIds]
    .filter(id => id !== currentUser.id && !direct.has(id))
    .map(id => ({ id, count: people.find(person => person.id === id).friends.filter(friendId => direct.has(friendId)).length }))
    .sort((a, b) => b.count - a.count);

  assert.deepEqual(ranked.slice(0, 2), [{ id: 4, count: 2 }, { id: 5, count: 1 }]);
  assert.ok(ranked.every(person => !direct.has(person.id)));
});

test('the prototype exposes only Milki’s assigned screen numbers', async () => {
  const app = await readFile(new URL('../src/App.jsx', import.meta.url), 'utf8');
  const ids = [...app.matchAll(/\{ id: '(\d+)', name:/g)].map(match => match[1]);
  assert.deepEqual(ids, ['01', '02', '03', '04', '05', '09', '10', '11']);
});
