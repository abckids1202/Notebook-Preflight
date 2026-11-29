export const API_BASE = "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { ...(options.body ? { "Content-Type": "application/json" } : {}), ...options.headers },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.detail || `Local service returned ${response.status}.`);
  }
  return payload;
}

export function getHealth() {
  return request("/api/health");
}

export function getProfile() {
  return request("/api/profile");
}

export function getFixtures() {
  return request("/api/fixtures");
}

export function getFixture(caseId) {
  return request(`/api/fixtures/${encodeURIComponent(caseId)}`);
}

export function reviewSubmission(payload) {
  return request("/api/review", { method: "POST", body: JSON.stringify(payload) });
}
