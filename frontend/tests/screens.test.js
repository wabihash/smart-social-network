import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { readdir } from 'node:fs/promises';
import { REPORT_LINES, SCREENS, activeTab, avatarColors, bfsLayers, firstName, initials, isToday, loadSavedUser, mutualText, networkLayout, parseRoute, saveUser, timeLabel } from '../src/lib/helpers.js';

test('the app lists every screen from 01 to 17', () => {
  assert.deepEqual(SCREENS.map(screen => screen.id), ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17']);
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
  for (const id of ['09', '10', '11', '12', '14', '15', '16', '17']) assert.equal(activeTab(id), 'profile');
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

test('no screen uses the old sample data', async () => {
  const dir = new URL('../src/screens/', import.meta.url);
  const files = await readdir(dir);
  const app = await readFile(new URL('../src/App.jsx', import.meta.url), 'utf8');
  assert.doesNotMatch(app, /data\.js/);
  for (const file of files) {
    const text = await readFile(new URL(file, dir), 'utf8');
    assert.doesNotMatch(text, /data\.js/, file);
    assert.doesNotMatch(text, /type="number"/, `${file} still has an id box`);
  }
  await assert.rejects(readFile(new URL('../src/data.js', import.meta.url)));
});

test('every screen calls the live API it needs', async () => {
  const read = name => readFile(new URL(`../src/screens/${name}`, import.meta.url), 'utf8');
  const api = await readFile(new URL('../src/api.js', import.meta.url), 'utf8');
  assert.match(api, /method: "POST"/);
  assert.match(api, /method: "DELETE"/);
  assert.match(await read('HomeScreen.jsx'), /loadSuggestions\(user\.id, 20\)/);
  assert.match(await read('HomeScreen.jsx'), /Let’s find your friends/);
  const suggestions = await read('SuggestionsScreen.jsx');
  assert.match(suggestions, /TOP MATCH/);
  assert.match(suggestions, /dismiss\(user\.id, person\.id\)/);
  assert.doesNotMatch(suggestions, /\.sort\(/, 'keep the API merge sort order');
  assert.match(await read('WhySuggestedScreen.jsx'), /whySuggested\(userId, candidateId\)/);
  assert.match(await read('MutualFriendsScreen.jsx'), /shared_friends/);
  assert.match(await read('DismissedScreen.jsx'), /undoDismiss\(user\.id, person\.id\)/);
  assert.match(await read('SearchScreen.jsx'), /search\(text, user\.id\)/);
  assert.match(await read('NetworkScreen.jsx'), /getNetwork\(user\.id\)/);
  const friends = await read('FriendsScreen.jsx');
  assert.match(friends, /removeFriend\(user\.id, person\.id\)/);
  assert.match(friends, /addFriend\(user\.id, person\.id\)/);
  const requests = await read('RequestsScreen.jsx');
  assert.match(requests, />Accept</);
  assert.match(requests, />Decline</);
  assert.match(requests, /Pending/);
  assert.match(await read('NotificationsScreen.jsx'), /markAllRead\(user\.id\)/);
  assert.match(await read('CleaningReportScreen.jsx'), /Go to the app/);
  assert.match(await read('PerformanceScreen.jsx'), /runBenchmark\(\)/);
  assert.match(await read('PerformanceScreen.jsx'), /runFriendsBenchmark\(\)/);
});

test('notification times and grouping', () => {
  const now = new Date(2026, 11, 22, 15, 0);
  assert.equal(timeLabel(new Date(2026, 11, 22, 14, 58).toISOString(), now), 'Just now');
  assert.equal(timeLabel(new Date(2026, 11, 22, 9, 30).toISOString(), now), 'This morning');
  assert.equal(timeLabel(new Date(2026, 11, 22, 13, 5).toISOString(), now), 'Today at 13:05');
  assert.equal(timeLabel(new Date(2026, 11, 21, 20, 0).toISOString(), now), 'Yesterday');
  assert.equal(timeLabel(new Date(2026, 11, 18, 10, 0).toISOString(), now), '18 Dec');
  assert.ok(isToday(new Date(2026, 11, 22, 1, 0).toISOString(), now));
  assert.ok(!isToday(new Date(2026, 11, 21, 23, 0).toISOString(), now));
  assert.equal(firstName('Selam Bekele'), 'Selam');
});

test('the network picture puts me in the middle, friends inside, candidates outside', () => {
  const pos = networkLayout({ user_id: 1, friends: [2, 3], candidates: [4, 5] }, 340);
  const dist = id => Math.hypot(pos[id].x - 170, pos[id].y - 170);
  assert.deepEqual(pos[1], { x: 170, y: 170 });
  assert.ok(dist(2) < dist(4) && dist(3) < dist(5));
  assert.ok(Math.abs(dist(2) - dist(3)) < 1);
});

test('the cleaning report has the four lines from the design doc', () => {
  assert.deepEqual(REPORT_LINES.map(line => line.key), ['duplicate_friendships', 'self_links', 'unknown_ids', 'blank_names']);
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
  for (const link of ['#14', '#09', '#10', '#11', '#13', '#12', '#16', '#17']) assert.ok(settings.includes(`"${link}"`), link);
  assert.match(settings, /Log out/);
});

test('performance helpers: growth and readable times', async () => {
  const { growth, formatMs } = await import('../src/lib/helpers.js');
  assert.deepEqual(growth([100, 10000], [0.2, 40]), { size: 100, time: 200 });
  assert.equal(growth([100, 1000], [0, 1]).time, null);
  assert.equal(formatMs(0.1234), '0.123 ms');
  assert.equal(formatMs(2.5), '2.50 ms');
  assert.equal(formatMs(33.47), '33.5 ms');
});

test('performance helpers: theory next to measurement', async () => {
  const { compareGrowth, formatTimes, theoryTimes } = await import('../src/lib/helpers.js');
  const verdict = (steps, times_ms) => compareGrowth([100, 10000], { steps, times_ms })?.verdict;
  assert.deepEqual(compareGrowth([100, 10000], { steps: [10, 1000], times_ms: [1, 150] }), { theory: 100, measured: 150, verdict: 'agrees' });
  assert.equal(verdict([10, 1000], [1, 270]), 'above');
  assert.equal(verdict([10, 1000], [1, 40]), 'below');
  assert.equal(verdict(undefined, [1, 40]), undefined);
  assert.equal(verdict([10, 1000], [0, 40]), undefined);
  assert.deepEqual(theoryTimes({ steps: [10, 50, 100], times_ms: [2, 9, 30] }), [2, 10, 20]);
  assert.equal(theoryTimes({ times_ms: [2, 9] }), null);
  assert.equal(formatTimes(0.93), '0.9×');
  assert.equal(formatTimes(1234.4), '1,234×');
});

test('the menu on the left lists every screen', async () => {
  const layout = await readFile(new URL('../src/components/Layout.jsx', import.meta.url), 'utf8');
  for (const id of ['04', '05', '06', '09', '10', '11', '12', '13', '14', '15', '16', '17']) {
    assert.ok(layout.includes(`screen: '${id}'`), `menu is missing screen ${id}`);
  }
  assert.match(layout, /className="ss-sidebar"/);
  assert.doesNotMatch(layout, /ss-bottom-bar/);
  assert.match(layout, /Log out/);
});

test('the Welcome drawing reaches people layer by layer', () => {
  const friendships = [['LD', 'SB'], ['YOU', 'RK'], ['LD', 'YOU'], ['RK', 'LD'], ['RK', 'SB'], ['SB', 'XY'], ['P', 'Q']];
  assert.deepEqual(bfsLayers('YOU', friendships), { YOU: 0, RK: 1, LD: 1, SB: 2, XY: 3 });
});
