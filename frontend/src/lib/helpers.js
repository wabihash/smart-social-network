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
