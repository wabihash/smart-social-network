export const API_BASE = import.meta.env?.VITE_API_BASE || "http://localhost:8000";

// One helper for every call. It throws an Error whose message is the API's
// "detail" text (for example "Wrong email or password"), and whose status is
// the HTTP status, so screens can show the right message.
async function request(path, options = {}) {
  let res;
  try {
    res = await fetch(`${API_BASE}${path}`, options);
  } catch {
    const error = new Error("Cannot reach the API. Is the backend running on port 8000?");
    error.status = 0;
    throw error;
  }
  if (res.status === 204) return null;
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const detail = body && typeof body.detail === "string" ? body.detail : `${path} failed: ${res.status}`;
    const error = new Error(detail);
    error.status = res.status;
    throw error;
  }
  return body;
}

// Browser-side memory of recent answers, so going back to a screen is
// instant instead of showing "Loading…". Each answer is kept for 60 seconds.
// Any change (POST, PUT, DELETE) empties it at once, so screens always show
// your own changes.
const CACHE_MS = 60 * 1000;
const cache = new Map();

export function clearCache() {
  cache.clear();
}

function get(path, { fresh = false } = {}) {
  const hit = cache.get(path);
  if (!fresh && hit && Date.now() - hit.time < CACHE_MS) return hit.promise;
  const promise = request(path);
  const entry = { time: Date.now(), promise };
  cache.set(path, entry);
  promise.catch(() => { if (cache.get(path) === entry) cache.delete(path); });
  return promise;
}

async function change(path, options) {
  try {
    return await request(path, options);
  } finally {
    clearCache();
  }
}

function sendJson(path, method, data) {
  return change(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

// Accounts (screens 02, 03)
// Same rule as the API: sign up and a changed profile email must use Gmail.
export function isGmail(email) {
  return /^[a-z0-9._%+-]+@gmail\.com$/i.test(email);
}

export function signup(name, email, password) {
  return sendJson("/auth/signup", "POST", { name, email, password });
}

export function login(email, password) {
  return sendJson("/auth/login", "POST", { email, password });
}

// Profile (screen 14)
export function getUser(userId) {
  return get(`/users/${userId}`);
}

export function updateProfile(userId, { name, bio, email }) {
  return sendJson(`/users/${userId}`, "PUT", { name, bio, email });
}

// Kept for older code: updates only the name.
export function updateUser(userId, name) {
  return sendJson(`/users/${userId}`, "PUT", { name });
}

export function uploadPhoto(userId, dataUrl) {
  return sendJson(`/users/${userId}/photo`, "PUT", { photo: dataUrl });
}

export function deletePhoto(userId) {
  return change(`/users/${userId}/photo`, { method: "DELETE" });
}

export function photoUrl(userId, version = 0) {
  return `${API_BASE}/users/${userId}/photo?v=${version}`;
}

// Suggestions (screens 04, 05, 07, 08, 13)
export function suggestions(userId, limit = 10) {
  return get(`/users/${userId}/suggestions?limit=${limit}`);
}

export function whySuggested(userId, candidateId) {
  return get(`/why-suggested?user_id=${userId}&candidate_id=${candidateId}`);
}

export function dismiss(userId, dismissedId) {
  return sendJson("/dismissed", "POST", { user_id: userId, dismissed_id: dismissedId });
}

export function undoDismiss(userId, dismissedId) {
  return change(`/dismissed/${userId}/${dismissedId}`, { method: "DELETE" });
}

export function dismissed(userId) {
  return get(`/dismissed?user_id=${userId}`);
}

// Friends and requests (screens 09, 10)
export function friends(userId) {
  return get(`/users/${userId}/friends`);
}

export function addFriend(userId, friendId) {
  return change(`/users/${userId}/friends/${friendId}`, { method: "POST" });
}

export function removeFriend(userId, friendId) {
  return change(`/users/${userId}/friends/${friendId}`, { method: "DELETE" });
}

export function sendFriendRequest(fromId, toId) {
  return sendJson("/friend-requests", "POST", { from_id: fromId, to_id: toId });
}

export function friendRequests(userId) {
  return get(`/users/${userId}/friend-requests`);
}

export function answerFriendRequest(requestId, status) {
  return sendJson(`/friend-requests/${requestId}`, "PUT", { status });
}

// Notifications (screen 11)
export function notifications(userId) {
  return get(`/users/${userId}/notifications`);
}

export function markAllRead(userId) {
  return change(`/users/${userId}/notifications/read-all`, { method: "PUT" });
}

// Search (screen 06), network (screen 12), cleaning report (screen 16)
export function search(prefix, userId, limit = 20, offset = 0) {
  const who = userId ? `&user_id=${userId}` : "";
  return get(`/users/search?prefix=${encodeURIComponent(prefix)}${who}&limit=${limit}&offset=${offset}`);
}

export function getNetwork(userId) {
  return get(`/users/${userId}/network`);
}

export function getCleaningReport() {
  return get("/cleaning-report");
}

// Performance (screen 17): time the algorithms on random networks.
export function runBenchmark(sizes = [100, 1000, 5000, 10000]) {
  return request(`/benchmark?sizes=${sizes.join(",")}`);
}

// The second test: the same number of users, more friends each.
export function runFriendsBenchmark() {
  return request("/benchmark/friends");
}

// Right after logging in, ask for the main screens' data in the background,
// so the first click on each screen is already instant. It waits a moment so
// the screen you are on loads first, then asks one question at a time, so it
// never makes your own clicks wait behind a queue of requests.
let preloadRun = 0;
export function preload(userId, delayMs = 1500) {
  const run = ++preloadRun;
  const steps = [
    () => suggestions(userId, 20),
    () => friends(userId),
    () => notifications(userId),
    () => friendRequests(userId),
    () => getNetwork(userId),
    () => dismissed(userId),
    () => getCleaningReport(),
  ];
  setTimeout(async () => {
    for (const step of steps) {
      if (run !== preloadRun) return;
      try { await step(); } catch { /* the screen will show the error itself */ }
    }
    try {
      const top = await suggestions(userId, 20);
      for (const person of top.items.slice(0, 3)) {
        if (run !== preloadRun) return;
        await whySuggested(userId, person.id).catch(() => {});
      }
    } catch { /* ignore */ }
  }, delayMs);
}

// Stop a background preload, for example when someone logs out.
export function stopPreload() {
  preloadRun += 1;
}
