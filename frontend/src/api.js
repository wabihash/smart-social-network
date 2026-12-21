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

function get(path) {
  return request(path);
}

function sendJson(path, method, data) {
  return request(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

// Accounts (screens 02, 03)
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
  return request(`/users/${userId}/photo`, { method: "DELETE" });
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
  return request(`/dismissed/${userId}/${dismissedId}`, { method: "DELETE" });
}

export function dismissed(userId) {
  return get(`/dismissed?user_id=${userId}`);
}

// Friends and requests (screens 09, 10)
export function friends(userId) {
  return get(`/users/${userId}/friends`);
}

export function addFriend(userId, friendId) {
  return request(`/users/${userId}/friends/${friendId}`, { method: "POST" });
}

export function removeFriend(userId, friendId) {
  return request(`/users/${userId}/friends/${friendId}`, { method: "DELETE" });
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
  return request(`/users/${userId}/notifications/read-all`, { method: "PUT" });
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
  return get(`/benchmark?sizes=${sizes.join(",")}`);
}
