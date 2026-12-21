import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { currentUser, recommendationsFor } from '../src/data.js';
import { SCREENS, activeTab, avatarColors, initials, loadSavedUser, mutualText, parseRoute, saveUser } from '../src/lib/helpers.js';

test('the sample graph recommends friend-of-friend candidates by shared friends', () => {
  const ranked = recommendationsFor(currentUser.id);
  assert.deepEqual(ranked.slice(0, 2).map(person => [person.id, person.mutual]), [[4, 2], [5, 1]]);
  assert.ok(ranked.every(person => !currentUser.friends.includes(person.id)));
});

test('the app lists every screen from 01 to 16', () => {
  assert.deepEqual(SCREENS.map(screen => screen.id), ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16']);
  assert.deepEqual(SCREENS.filter(screen => screen.public).map(screen => screen.id), ['01', '02', '03', '16']);
});

test('routes send signed out people to Welcome and signed in people past the auth screens', () => {
  assert.deepEqual(parseRoute('', false), { screen: '01', param: null });
  assert.deepEqual(parseRoute('#14', false), { screen: '01', param: null });
  assert.deepEqual(parseRoute('#03', false), { screen: '03', param: null });
  assert.deepEqual(parseRoute('#16', false), { screen: '16', param: null });
  assert.deepEqual(parseRoute('', true), { screen: '04', param: null });
  assert.deepEqual(parseRoute('#02', true), { screen: '04', param: null });
  assert.deepEqual(parseRoute('#07/4', true), { screen: '07', param: '4' });
  assert.deepEqual(parseRoute('#99', true), { screen: '04', param: null });
});

test('the bottom bar highlights the right tab', () => {
  assert.equal(activeTab('04'), 'home');
  assert.equal(activeTab('06'), 'search');
  for (const id of ['05', '07', '08', '13']) assert.equal(activeTab(id), 'suggestions');
  for (const id of ['09', '10', '11', '12', '14', '15', '16']) assert.equal(activeTab(id), 'profile');
});

test('avatar helpers give initials and a stable colour', () => {
  assert.equal(initials('Abel Tadesse'), 'AT');
  assert.equal(initials('Selam Mulu Bekele'), 'SB');
  assert.equal(initials('liya'), 'LI');
  assert.equal(initials('  '), '?');
  assert.deepEqual(avatarColors(3), avatarColors(11));
  assert.notDeepEqual(avatarColors(1), avatarColors(2));
  assert.equal(mutualText(1), '1 mutual friend');
  assert.equal(mutualText(2), '2 mutual friends');
});

test('the signed in user is saved and restored', () => {
  const store = new Map();
  const storage = { getItem: key => store.get(key) ?? null, setItem: (key, value) => store.set(key, value), removeItem: key => store.delete(key) };
  assert.equal(loadSavedUser(storage), null);
  saveUser(storage, { id: 1, name: 'Abel Tadesse' });
  assert.deepEqual(loadSavedUser(storage), { id: 1, name: 'Abel Tadesse' });
  saveUser(storage, null);
  assert.equal(loadSavedUser(storage), null);
  storage.setItem('ssn.user', 'not json');
  assert.equal(loadSavedUser(storage), null);
});

test('friend changes update the recommendation candidates', () => {
  const afterAddingSelam = recommendationsFor(currentUser.id, [], [...currentUser.friends, 4]);
  assert.ok(afterAddingSelam.every(person => person.id !== 4));

  const afterRemovingRuth = recommendationsFor(currentUser.id, [], [3]);
  assert.ok(afterRemovingRuth.every(person => person.id !== 2));
});

test('assigned screens implement suggestion dismissal, requests, and friend management', async () => {
  const legacy = await readFile(new URL('../src/screens/LegacyScreens.jsx', import.meta.url), 'utf8');
  const api = await readFile(new URL('../src/api.js', import.meta.url), 'utf8');
  assert.match(legacy, /onDismiss\(person\.id\)/);
  assert.match(legacy, /onRemoveFriend\(person\.id\)/);
  assert.match(legacy, /getNetwork\(currentUser\.id\)/);
  assert.match(api, /method: "POST"/);
  assert.match(api, /method: "DELETE"/);
  assert.match(legacy, />Accept</);
  assert.match(legacy, />Decline</);
});

test('account screens call the real API and show its errors', async () => {
  const auth = await readFile(new URL('../src/screens/AuthScreens.jsx', import.meta.url), 'utf8');
  const edit = await readFile(new URL('../src/screens/EditProfileScreen.jsx', import.meta.url), 'utf8');
  const settings = await readFile(new URL('../src/screens/SettingsScreen.jsx', import.meta.url), 'utf8');
  assert.match(auth, /signup\(/);
  assert.match(auth, /login\(/);
  assert.match(auth, /409/);
  assert.match(auth, /Wrong email or password/);
  assert.doesNotMatch(auth, /Forgot password/);
  assert.match(edit, /uploadPhoto\(/);
  assert.match(edit, /updateProfile\(/);
  assert.match(edit, /Change photo/);
  for (const link of ['#14', '#09', '#10', '#11', '#13', '#12', '#16']) assert.ok(settings.includes(`"${link}"`), link);
  assert.match(settings, /Log out/);
});
