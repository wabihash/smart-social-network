// End-to-end test of the whole demo: real API, real database, real screens.
//
// Before running:
//   1. Reset the database: run db/reset_demo.sql, then db/seed.sql.
//   2. Start the API on port 8000 and the app on port 5173 (see README).
//   3. Set DEMO_PASSWORD to the demo users' password (it is never stored in the repo).
// Then, in frontend/:  npm run e2e
//
// The steps follow the demo order in the build plan and run one after another,
// because each step uses what the step before it changed.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import http from 'node:http';
import { after, before, test } from 'node:test';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const APP = process.env.E2E_APP || 'http://localhost:5173/';
const API = process.env.E2E_API || 'http://localhost:8000';
const PASSWORD = process.env.DEMO_PASSWORD;

let browser;
let page;
const pageErrors = [];

const clean = text => (text || '').replace(/\s+/g, ' ').trim();
const textOf = async selector => clean(await page.locator(selector).first().textContent());
const squash = text => String(text).replace(/\s+/g, '');

// Checks that each part appears in the text, in this order. Spaces are
// ignored, because the page puts names and counts in separate elements.
function assertInOrder(text, parts) {
  const flat = squash(text);
  let from = 0;
  for (const part of parts) {
    const at = flat.indexOf(squash(part), from);
    assert.ok(at >= 0, `Expected "${part}" (in order) in: ${text}`);
    from = at + squash(part).length;
  }
}

async function settle() {
  await page.waitForLoadState('networkidle');
  // .ss-loading is on the page (hidden for its first 0.4 s) until the data arrives.
  await page.waitForFunction(() => !document.querySelector('.ss-loading'));
}
async function open(hash) {
  await page.goto(`${APP}#${hash}`);
  await settle();
}
async function logIn(email) {
  await open('03');
  await page.fill('input[type=email]', email);
  await page.fill('input[type=password]', PASSWORD);
  await page.click('button[type=submit]');
  await page.waitForURL(/#04$/);
  await settle();
}
async function logOut() {
  await open('15');
  await page.click('text=Log out');
  await page.waitForURL(/#01$/);
}

// Plain node:http GET, so the check does not depend on fetch or proxy settings.
function getJson(path, seconds = 60) {
  return new Promise((resolve, reject) => {
    const request = http.get(`${API}${path}`, { timeout: seconds * 1000 }, response => {
      let body = '';
      response.setEncoding('utf8');
      response.on('data', chunk => { body += chunk; });
      response.on('end', () => {
        try { resolve(JSON.parse(body)); } catch { reject(new Error(`${path} returned ${response.statusCode}, not JSON: ${body.slice(0, 200)}`)); }
      });
    });
    request.on('timeout', () => request.destroy(new Error(`${path} timed out after ${seconds} s`)));
    request.on('error', reject);
  });
}

before(async () => {
  assert.ok(PASSWORD, 'Set DEMO_PASSWORD to the demo users\' password before running the end-to-end test.');
  let health;
  try {
    health = await getJson('/health');
  } catch (error) {
    assert.fail(`Could not reach the API at ${API}/health: ${error.code || ''} ${error.message}`);
  }
  assert.equal(health?.status, 'healthy', `The API at ${API}/health answered ${JSON.stringify(health)}`);
  // The first database call can be slow while a suspended Neon compute wakes up.
  // The API keeps reads for up to 10 seconds, so a reset made in the Neon SQL
  // editor a moment ago may take that long to show: keep checking for 20 s.
  const started = Date.now();
  let fresh = false;
  let seen = '';
  while (!fresh && Date.now() - started < 20000) {
    const seed = await getJson('/users/1/suggestions');
    const friends = await getJson('/users/1/friends');
    const requests = await getJson('/users/1/friend-requests');
    seen = JSON.stringify(seed.items.map(item => [item.name, item.mutual]));
    fresh = seen === JSON.stringify([['Selam Bekele', 2], ['Dawit Alemu', 1]])
      && friends.total === 2 && requests.received.length === 2 && requests.sent.length === 0;
    if (!fresh) await new Promise(resolve => setTimeout(resolve, 2000));
  }
  console.log(`Database check took ${((Date.now() - started) / 1000).toFixed(1)} s`);
  assert.ok(fresh, `The database is not freshly seeded (suggestions for Abel: ${seen}). Run db/reset_demo.sql, then db/seed.sql.`);
  browser = await chromium.launch();
  page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.setDefaultTimeout(45000);
  page.on('pageerror', error => pageErrors.push(error.message));
});

after(async () => {
  await browser?.close();
});

test('16 Load data shows the cleaning report before logging in', async () => {
  await open('16');
  for (const name of ['dirty_users', 'dirty_friendships']) {
    assert.match(await textOf(`.ss-file:has-text("${name}")`), /Loaded/);
  }
  const report = await textOf('.ss-menu');
  assertInOrder(report, ['Duplicate friendships 2 removed']);
  assertInOrder(report, ['Friendships with oneself 1 removed']);
  assertInOrder(report, ['Friendships with unknown IDs 2 removed']);
  assertInOrder(report, ['Users with a blank name 1 removed']);
  await page.click('text=Duplicate friendships');
  assertInOrder(await textOf('.ss-skipped'), ['duplicate friendship']);
});

test('01 to 03 sign up, Gmail only, duplicate email, wrong password, log out and log in', async () => {
  await open('01');
  await page.click('text=Get started');
  const email = `e2e.${Date.now()}@gmail.com`;
  await page.fill('input[autocomplete=name]', 'Test Student');
  await page.fill('input[type=email]', email);
  await page.fill('input[type=password]', 'e2e-test-pass');
  await page.click('button[type=submit]');
  await page.waitForURL(/#04$/);
  await settle();
  assertInOrder(await textOf('.ss-home'), ['Welcome back, Test']);
  assertInOrder(await textOf('.ss-home'), ['Let’s find your friends']);
  await logOut();

  await open('02');
  await page.fill('input[autocomplete=name]', 'Someone Else');
  await page.fill('input[type=email]', 'someone@example.com');
  await page.fill('input[type=password]', 'another-pass');
  await page.click('button[type=submit]');
  assertInOrder(await textOf('.ss-message'), ['Use a Gmail address']);
  await page.fill('input[type=email]', email.toUpperCase());
  await page.click('button[type=submit]');
  await page.locator('.ss-message', { hasText: 'already' }).waitFor();
  assertInOrder(await textOf('.ss-message'), ['already has an account']);

  await open('03');
  await page.fill('input[type=email]', 'abel@example.com');
  await page.fill('input[type=password]', 'not-the-password');
  await page.click('button[type=submit]');
  assertInOrder(await textOf('.ss-message'), ['Wrong email or password']);

  await logIn('abel@example.com');
});

test('signed-out visitors cannot open inner screens', async () => {
  await logOut();
  await open('14');
  await page.waitForURL(/#01$/);
  await logIn('abel@example.com');
});

test('14 and 15 edit the bio and upload a photo that shows on Home', async () => {
  await open('15');
  assertInOrder(await textOf('.ss-profile-header'), ['Abel Tadesse']);
  await page.click('text=Edit profile');
  await settle();
  await page.fill('textarea', 'Product designer in Addis Ababa.');
  await page.click('text=Save changes');
  assert.match(await textOf('.ss-message-ok'), /Saved/);
  // Abel keeps the @example.com address, but cannot change to another non-Gmail one.
  await page.fill('input[type=email]', 'abel@yahoo.com');
  await page.click('text=Save changes');
  await page.waitForSelector('text=Use a Gmail address');
  // A tiny PNG made on the fly, so the test needs no picture file.
  const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');
  await page.setInputFiles('input[type=file]', { name: 'me.png', mimeType: 'image/png', buffer: png });
  await page.waitForSelector('text=Photo updated.');
  await page.reload();
  await settle();
  assert.equal(await page.inputValue('textarea'), 'Product designer in Addis Ababa.');
  await open('04');
  await page.waitForSelector('.ss-home-header img');
});

test('04 and 05 suggestions in merge sort order, Add turns into Requested', async () => {
  await open('04');
  const home = await textOf('.ss-home');
  assertInOrder(home, ['Friends See all RK Ruth LD Liya']);
  assertInOrder(home, ['Selam Bekele 2 mutual friends ', 'Dawit Alemu 1 mutual friend']);
  await open('05');
  assertInOrder(await textOf('.ss-top-match'), ['TOP MATCH ', 'Selam Bekele 2 mutual friends']);
  await page.click('.ss-top-match >> text=Add friend');
  await page.waitForSelector('.ss-top-match >> text=Requested');
});

test('13 dismiss Dawit, see him on Dismissed, Undo puts him back', async () => {
  await open('05');
  await page.click('[aria-label="Dismiss Dawit Alemu"]');
  await page.waitForSelector('text=Dawit Alemu was dismissed.');
  await open('13');
  assertInOrder(await textOf('.ss-list'), ['Dawit Alemu 1 mutual friend']);
  await page.click('text=Undo');
  await page.waitForSelector('text=Nothing hidden');
  await open('05');
  assertInOrder(await textOf('.ss-list'), ['Dawit Alemu']);
});

test('07 and 08 why Selam is suggested, with the path and mutual friends', async () => {
  await open('07/4');
  const why = await textOf('.ss-screen');
  assertInOrder(why, ['Selam Bekele 2 mutual friends with you Requested']);
  assertInOrder(why, ['You ', 'Liya (friend) ', 'Selam']);
  await page.click('.ss-more');
  await page.waitForURL(/#08\/4$/);
  await page.waitForSelector('text=friends you share with');
  assertInOrder(await textOf('.ss-screen'), ['2 friends you share with Selam Bekele ', 'Liya Daniel Friend ', 'Ruth Kebede Friend']);
});

test('06 search "Ab" lists four names from the Trie, Abel marked You', async () => {
  await open('06');
  await page.fill('.ss-search-box input', 'Ab');
  await page.waitForSelector('text=4 names start with');
  const rows = await page.locator('.ss-person-row strong').allTextContents();
  assert.deepEqual(rows, ['Abel Tadesse', 'Abenet Kassa', 'Abigail Mekonnen', 'Abraham Desta']);
  assertInOrder(await textOf('.ss-person-row'), ['Abel Tadesse You']);
  assert.equal(await page.locator('.ss-match').first().textContent(), 'Ab');
});

test('12 my network: friends solid, people two steps away dashed', async () => {
  await open('12');
  assertInOrder(await textOf('.ss-legend'), ['Friends (2) ', 'People you may know (2)']);
  const dashed = await page.locator('circle[stroke-dasharray]').count();
  assert.equal(dashed, 2);
  const names = await page.locator('.ss-net-name').allTextContents();
  assert.deepEqual([...names].sort(), ['Dawit', 'Liya', 'Ruth', 'Selam']);
});

test('09 my friends: add Abraham from search, then remove him', async () => {
  await open('09');
  await page.fill('.ss-search-box input', 'Abra');
  await page.waitForSelector('.ss-list >> text=Abraham Desta');
  await page.click('.ss-list >> text=Add');
  await page.waitForSelector('[aria-label="More for Abraham Desta"]');
  await page.click('[aria-label="More for Abraham Desta"]');
  await page.click('.ss-popup');
  await page.waitForSelector('[aria-label="More for Abraham Desta"]', { state: 'detached' });
  await page.reload();
  await settle();
  const friends = await textOf('.ss-list');
  assert.doesNotMatch(friends, /Abraham/);
  assertInOrder(friends, ['Ruth Kebede ', 'Liya Daniel']);
});

test('10 friend requests: accept Abenet, she joins My friends', async () => {
  await open('10');
  const requests = await textOf('.ss-screen');
  assertInOrder(requests, ['Received 2 ', 'Abenet Kassa ', 'Abigail Mekonnen']);
  assertInOrder(requests, ['Sent 1 ', 'Selam Bekele Pending']);
  await page.click('.ss-request:has-text("Abenet Kassa") >> text=Accept');
  await page.waitForSelector('text=Abenet Kassa is now your friend.');
  await open('09');
  assertInOrder(await textOf('.ss-list'), ['Abenet Kassa']);
});

test('11 notifications for Abenet and Ruth, and Mark all read', async () => {
  await logOut();
  await logIn('abenet@example.com');
  await open('11');
  assertInOrder(await textOf('.ss-screen'), ['Abel Tadesse accepted your friend request.']);
  const unread = await page.locator('.ss-note-item.unread').count();
  assert.ok(unread > 0);
  await open('04');
  await page.waitForSelector('.ss-bell-new .ss-badge');
  assert.equal(await page.locator('.ss-bell .ss-badge').textContent(), String(unread), 'the bell badge matches the unread list');
  await open('11');
  await page.click('text=Mark all read');
  await page.waitForFunction(() => document.querySelectorAll('.ss-note-item.unread').length === 0);
  await open('04');
  await page.waitForSelector('.ss-home-header');
  await page.waitForTimeout(500);
  assert.equal(await page.locator('.ss-bell .ss-badge').count(), 0, 'no badge once everything is read');

  await logOut();
  await logIn('ruth@example.com');
  await open('11');
  assertInOrder(await textOf('.ss-screen'), ['New suggestion: Abenet Kassa, 1 mutual friend.']);
});

test('17 performance: the benchmark times every algorithm at four sizes', async () => {
  await open('15');
  await page.click('text=Performance');
  await page.waitForURL(/#17$/);
  await page.click('text=Run benchmark');
  await page.waitForSelector('text=Full recommendation', { timeout: 60000 });
  assert.equal(await page.locator('.ss-bench').count(), 7);
  assert.equal(await page.locator('.ss-bench-row').count(), 28);
  assertInOrder(await textOf('.ss-bench'), ['Build the graph', 'O(V + E)', '100', '1,000', '5,000', '10,000', 'more users']);
  await page.click('text=Show as table');
  assert.equal(await page.locator('.ss-bench-table tbody tr').count(), 7);
  // The second test: the same users, more friends each.
  await page.click('text=Run friends test');
  await page.waitForSelector('.ss-friends-test .ss-bench', { timeout: 120000 });
  assert.equal(await page.locator('.ss-friends-test .ss-bench').count(), 5);
  assert.equal(await page.locator('.ss-friends-test .ss-bench-row').count(), 15);
  assertInOrder(await textOf('.ss-friends-test .ss-bench'), ['Build the graph', 'O(V + E)', '10', '50', '100', 'more friends']);
});

test('the menu on the left reaches every screen and marks the open one', async () => {
  await open('04');
  await page.waitForSelector('#ss-menu');
  assert.equal(await page.locator('#ss-menu .ss-side-item.active').textContent(), 'Home');
  for (const [label, hash] of [['Search people', '06'], ['People you may know', '05'], ['My friends', '09'],
    ['Friend requests', '10'], ['Notifications', '11'], ['My network', '12'], ['Dismissed', '13'],
    ['Edit profile', '14'], ['Settings', '15'], ['Load data', '16'], ['Performance', '17']]) {
    await page.click(`#ss-menu a.ss-side-item:has-text("${label}")`);
    await page.waitForURL(new RegExp(`#${hash}$`));
    await page.waitForSelector(`#ss-menu .ss-side-item.active:has-text("${label}")`);
  }
  await open('07/4');
  await page.waitForSelector('#ss-menu .ss-side-item.active:has-text("People you may know")');
  await page.goBack();
});

test('the back arrow returns to the screen you came from', async () => {
  const back = async expected => {
    await page.click('[aria-label="Back"]');
    await page.waitForURL(new RegExp(`#${expected}$`));
  };
  await logOut();
  await logIn('abel@example.com');
  // Home bell, then back: Home again, not Settings.
  await page.click('.ss-bell');
  await page.waitForURL(/#11$/);
  await back('04');
  // Settings, Notifications, back: Settings.
  await page.click('#ss-menu a.ss-side-item:has-text("Settings")');
  await page.waitForURL(/#15$/);
  await page.click('.ss-screen a[href="#11"]');
  await page.waitForURL(/#11$/);
  await back('15');
  // Every Settings row opens its screen and comes back to Settings.
  for (const hash of ['14', '09', '10', '11', '13', '12', '16', '17']) {
    await page.click(`.ss-screen a[href="#${hash}"]`);
    await page.waitForURL(new RegExp(`#${hash}$`));
    await back('15');
  }
  // Menu to Performance, then back: wherever you were (Settings).
  await page.click('#ss-menu a.ss-side-item:has-text("Performance")');
  await page.waitForURL(/#17$/);
  await back('15');
  // Suggestions, Why suggested, Mutual friends, and back twice.
  await page.click('#ss-menu a.ss-side-item:has-text("People you may know")');
  await page.waitForURL(/#05$/);
  await settle();
  await page.click('.ss-top-person');
  await page.waitForURL(/#07\/\d+$/);
  await settle();
  await page.click('.ss-more');
  await page.waitForURL(/#08\/\d+$/);
  await page.click('[aria-label="Back"]');
  await page.waitForURL(/#07\/\d+$/);
  await back('05');
  // Home "See all" links and the search box, and back to Home.
  await page.click('#ss-menu a.ss-side-item:has-text("Home")');
  await page.waitForURL(/#04$/);
  await settle();
  for (const hash of ['09', '05', '06']) {
    await page.click(`.ss-home a[href="#${hash}"] >> nth=0`);
    await page.waitForURL(new RegExp(`#${hash}$`));
    await back('04');
  }
  // Opened directly (after a refresh) there is no history: go to the usual parent.
  await page.goto(`${APP}#11`);
  await page.reload();
  await settle();
  await back('15');
});

test('a screen opened again appears at once, from memory', async () => {
  await open('09');
  await page.waitForSelector('.ss-person-row');
  await page.click('#ss-menu a.ss-side-item:has-text("Home")');
  await page.waitForSelector('.ss-home-header');
  const started = Date.now();
  await page.click('#ss-menu a.ss-side-item:has-text("My friends")');
  await page.waitForSelector('.ss-person-row');
  assert.ok(Date.now() - started < 400, `My friends took ${Date.now() - started} ms the second time`);
  assert.equal(await page.locator('.ss-loading:visible').count(), 0);
});

test('no screen threw a JavaScript error', () => {
  assert.deepEqual(pageErrors, []);
});
