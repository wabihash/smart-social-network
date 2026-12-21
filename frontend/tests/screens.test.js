import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { currentUser, people, recommendationsFor } from '../src/data.js';

test('the sample graph recommends friend-of-friend candidates by shared friends', () => {
  const ranked = recommendationsFor(currentUser.id);
  assert.deepEqual(ranked.slice(0, 2).map(person => [person.id, person.mutual]), [[4, 2], [5, 1]]);
  assert.ok(ranked.every(person => !currentUser.friends.includes(person.id)));
});

test('the prototype exposes every assigned screen number', async () => {
  const app = await readFile(new URL('../src/App.jsx', import.meta.url), 'utf8');
  const screens = [...app.matchAll(/\{ id: '(\d+)', name: '([^']+)'/g)].map(match => [match[1], match[2]]);
  assert.deepEqual(screens, [['01', 'Welcome'], ['02', 'Sign up'], ['03', 'Log in'], ['04', 'Suggestions'], ['05', 'Ranked suggestions'], ['06', 'Search'], ['07', 'Why suggested'], ['09', 'Friends'], ['10', 'Requests'], ['11', 'Notifications'], ['12', 'My network'], ['13', 'Dismissed'], ['14', 'Profile'], ['16', 'Cleaning report']]);
});

test('friend changes update the recommendation candidates', () => {
  const afterAddingSelam = recommendationsFor(currentUser.id, [], [...currentUser.friends, 4]);
  assert.ok(afterAddingSelam.every(person => person.id !== 4));

  const afterRemovingRuth = recommendationsFor(currentUser.id, [], [3]);
  assert.ok(afterRemovingRuth.every(person => person.id !== 2));
});

test('assigned screens implement suggestion dismissal, requests, and friend management', async () => {
  const app = await readFile(new URL('../src/App.jsx', import.meta.url), 'utf8');
  const api = await readFile(new URL('../src/api.js', import.meta.url), 'utf8');
  assert.match(app, /onDismiss\(person\.id\)/);
  assert.match(app, /onRemoveFriend\(person\.id\)/);
  assert.match(app, /getNetwork\(currentUser\.id\)/);
  assert.match(api, /method: "POST"/);
  assert.match(api, /method: "DELETE"/);
  assert.match(app, />Accept</);
  assert.match(app, />Decline</);
});
