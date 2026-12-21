const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

async function get(path) {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return res.json();
}

// Sara's API: GET /users/search?prefix=...&limit=...&offset=...
// Returns { items: [{id, name}], limit, offset, total }
export function search(prefix) {
  return get(`/users/search?prefix=${encodeURIComponent(prefix)}`);
}

// Not built yet on sara/api-endpoints — placeholder for screens 07/08 and 13
export function whySuggested(userId, candidateId) {
  return get(`/why-suggested?user_id=${userId}&candidate_id=${candidateId}`);
}

export function dismissed(userId) {
  return get(`/dismissed?user_id=${userId}`);
}
export function getUser(userId) {
  return get(`/users/${userId}`);
}

export function updateUser(userId, name) {
  return fetch(`${API_BASE}/users/${userId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  }).then((r) => {
    if (!r.ok) throw new Error(`updateUser failed: ${r.status}`);
    return r.json();
  });
}
export function getNetwork(userId) {
  return get(`/users/${userId}/network`);
}

export function addFriend(userId, friendId) {
  return fetch(`${API_BASE}/users/${userId}/friends/${friendId}`, { method: "POST" }).then(async (res) => {
    const body = await res.json();
    if (!res.ok) throw new Error(body.detail || `addFriend failed: ${res.status}`);
    return body;
  });
}

export function removeFriend(userId, friendId) {
  return fetch(`${API_BASE}/users/${userId}/friends/${friendId}`, { method: "DELETE" }).then(async (res) => {
    const body = await res.json();
    if (!res.ok) throw new Error(body.detail || `removeFriend failed: ${res.status}`);
    return body;
  });
}
export function getCleaningReport() {
  return get(`/cleaning-report`);
}
