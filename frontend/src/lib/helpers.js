// Small pure helpers shared by the screens. No React here, so node --test can
// check them directly.

export const SCREENS = [
  { id: '01', name: 'Welcome', public: true },
  { id: '02', name: 'Sign up', public: true },
  { id: '03', name: 'Log in', public: true },
  { id: '04', name: 'Home' },
  { id: '05', name: 'Ranked suggestions' },
  { id: '06', name: 'Search' },
  { id: '07', name: 'Why suggested' },
  { id: '08', name: 'Suggestion detail' },
  { id: '09', name: 'My friends' },
  { id: '10', name: 'Friend requests' },
  { id: '11', name: 'Notifications' },
  { id: '12', name: 'My network' },
  { id: '13', name: 'Dismissed' },
  { id: '14', name: 'Edit profile' },
  { id: '15', name: 'Settings' },
  { id: '16', name: 'Cleaning report', public: true },
  { id: '17', name: 'Performance' },
];

const SCREEN_IDS = new Set(SCREENS.map(screen => screen.id));
const PUBLIC_IDS = new Set(SCREENS.filter(screen => screen.public).map(screen => screen.id));

// "#07/4" -> { screen: '07', param: '4' }. Unknown or empty hashes go to the
// welcome screen when signed out and the home screen when signed in.
export function parseRoute(hash, signedIn) {
  const [rawScreen = '', param = null] = String(hash || '').replace(/^#\/?/, '').split('/');
  const fallback = signedIn ? '04' : '01';
  let screen = SCREEN_IDS.has(rawScreen) ? rawScreen : fallback;
  if (!signedIn && !PUBLIC_IDS.has(screen)) screen = '01';
  if (signedIn && ['01', '02', '03'].includes(screen)) screen = '04';
  return { screen, param: param || null };
}

export function isPublicScreen(id) {
  return PUBLIC_IDS.has(id);
}

// Which bottom bar tab lights up for a screen.
export function activeTab(screen) {
  if (screen === '04') return 'home';
  if (screen === '06') return 'search';
  if (['05', '07', '08', '13'].includes(screen)) return 'suggestions';
  return 'profile';
}

export function initials(name) {
  const parts = String(name || '').trim().split(/\s+/).filter(Boolean);
  if (!parts.length) return '?';
  const letters = parts.length === 1 ? parts[0].slice(0, 2) : parts[0][0] + parts[parts.length - 1][0];
  return letters.toUpperCase();
}

// Soft pastel colours like the mockups. The same id always gets the same pair.
const PALETTE = [
  ['#dcefe6', '#1f6b55'],
  ['#f6e3cf', '#8a5a26'],
  ['#e3e4f7', '#45498f'],
  ['#f5dde3', '#8c3b51'],
  ['#e4f0d2', '#4d6b23'],
  ['#d9ecf3', '#2b6178'],
  ['#efe2f4', '#6e3f82'],
  ['#f3edd0', '#76651d'],
];

export function avatarColors(id) {
  const index = Math.abs(Number(id) || 0) % PALETTE.length;
  const [background, color] = PALETTE[index];
  return { background, color };
}

export function mutualText(count) {
  const n = Number(count) || 0;
  return `${n} mutual ${n === 1 ? 'friend' : 'friends'}`;
}

const STORAGE_KEY = 'ssn.user';

export function loadSavedUser(storage) {
  try {
    const raw = storage?.getItem(STORAGE_KEY);
    const user = raw ? JSON.parse(raw) : null;
    return user && Number.isInteger(user.id) ? user : null;
  } catch {
    return null;
  }
}

export function saveUser(storage, user) {
  try {
    if (user) storage?.setItem(STORAGE_KEY, JSON.stringify(user));
    else storage?.removeItem(STORAGE_KEY);
  } catch {
    // Private mode or storage full: the app still works for this tab.
  }
}

export function firstName(name) {
  return String(name || '').trim().split(/\s+/)[0] || '';
}

// Notification times: "Just now", "This morning", "Today at 15:40",
// "Yesterday" or a short date like "18 Dec".
export function timeLabel(iso, now = new Date()) {
  const when = new Date(iso);
  if (Number.isNaN(when.getTime())) return '';
  const seconds = (now - when) / 1000;
  if (seconds < 300) return 'Just now';
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const startOfYesterday = new Date(startOfToday.getTime() - 86400000);
  if (when >= startOfToday) {
    if (when.getHours() < 12) return 'This morning';
    return `Today at ${String(when.getHours()).padStart(2, '0')}:${String(when.getMinutes()).padStart(2, '0')}`;
  }
  if (when >= startOfYesterday) return 'Yesterday';
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  return `${when.getDate()} ${months[when.getMonth()]}`;
}

export function isToday(iso, now = new Date()) {
  const when = new Date(iso);
  return when.getFullYear() === now.getFullYear() && when.getMonth() === now.getMonth() && when.getDate() === now.getDate();
}

// Places people for the My network picture: me in the middle, friends on an
// inner ring, people two steps away on an outer ring.
export function networkLayout(network, size = 340) {
  const centre = size / 2;
  const positions = { [network.user_id]: { x: centre, y: centre } };
  const ring = (ids, radius, turn) => ids.forEach((id, i) => {
    const angle = (2 * Math.PI * i) / Math.max(ids.length, 1) - Math.PI / 2 + turn;
    positions[id] = { x: Math.round(centre + radius * Math.cos(angle)), y: Math.round(centre + radius * Math.sin(angle)) };
  });
  ring(network.friends || [], size * 0.26, 0);
  ring(network.candidates || [], size * 0.42, Math.PI / Math.max((network.candidates || []).length, 2));
  return positions;
}

// Which skipped rows belong to each line of the cleaning report.
export const REPORT_LINES = [
  { key: 'duplicate_friendships', label: 'Duplicate friendships', match: 'duplicate', table: 'friendships' },
  { key: 'self_links', label: 'Friendships with oneself', match: 'self', table: 'friendships' },
  { key: 'unknown_ids', label: 'Friendships with unknown IDs', match: 'unknown', table: 'friendships' },
  { key: 'blank_names', label: 'Users with a blank name', match: 'blank', table: 'users' },
];

// Performance screen: readable names, and how much slower the biggest size
// was than the smallest, next to how much bigger it was.
export const BENCH_LABELS = {
  'build graph': 'Build the graph',
  'build trie': 'Build the trie',
  'bfs depth 2': 'BFS, two steps',
  'count mutuals': 'Count mutual friends',
  'merge sort candidates': 'Merge sort candidates',
  "trie prefix 'User'": 'Trie prefix search',
  'recommend (full)': 'Full recommendation',
};

export function growth(sizes, times) {
  const first = times[0];
  const last = times[times.length - 1];
  return {
    size: sizes[sizes.length - 1] / sizes[0],
    time: first > 0 ? last / first : null,
  };
}

// Theory next to measurement: how much the Big-O steps grew from the smallest
// size to the biggest, how much the time grew, and whether they agree. Up to
// 2 times apart counts as agreeing, because times change a little every run.
export function compareGrowth(sizes, op) {
  const measured = growth(sizes, op.times_ms).time;
  const theory = growth(sizes, op.steps || [0]).time;
  if (measured === null || theory === null) return null;
  const gap = measured / theory;
  const verdict = gap > 2 ? 'above' : gap < 0.5 ? 'below' : 'agrees';
  return { theory, measured, verdict };
}

// The times to expect if the operation followed Big-O exactly: start from the
// first measured time, then grow like the steps.
export function theoryTimes(op) {
  if (!op.steps || !(op.steps[0] > 0)) return null;
  return op.steps.map(steps => op.times_ms[0] * (steps / op.steps[0]));
}

export const VERDICT_LABELS = {
  agrees: '✓ Agrees',
  above: '↑ Slower than theory',
  below: '↓ Faster than theory',
};

export function formatTimes(ratio) {
  return `${ratio < 10 ? ratio.toFixed(1) : Math.round(ratio).toLocaleString('en-US')}×`;
}

export function formatMs(ms) {
  if (ms >= 100) return `${ms.toFixed(0)} ms`;
  if (ms >= 10) return `${ms.toFixed(1)} ms`;
  if (ms >= 1) return `${ms.toFixed(2)} ms`;
  return `${ms.toFixed(3)} ms`;
}

// Breadth-first search over a small list of friendships. Returns how many
// steps each person is from the start: { YOU: 0, friend: 1, theirFriend: 2 }.
export function bfsLayers(start, friendships) {
  const layers = { [start]: 0 };
  const queue = [start];
  for (const person of queue) {
    for (const [a, b] of friendships) {
      const next = a === person ? b : b === person ? a : null;
      if (next !== null && !(next in layers)) {
        layers[next] = layers[person] + 1;
        queue.push(next);
      }
    }
  }
  return layers;
}
