const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

async function get(path) {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return res.json();
}

export function search(prefix) {
  return get(`/search?prefix=${encodeURIComponent(prefix)}`);
}

export function whySuggested(userId, candidateId) {
  return get(`/why-suggested?user_id=${userId}&candidate_id=${candidateId}`);
}

export function dismissed(userId) {
  return get(`/dismissed?user_id=${userId}`);
}