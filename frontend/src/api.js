export const API_BASE = import.meta.env.VITE_API_BASE || "";

const INVITE_SESSION_KEY = "notebook-preflight-invite-v1";

function inviteToken() {
  if (typeof window === "undefined") return "";
  try {
    const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
    const fromLink = params.get("invite");
    if (fromLink) {
      window.sessionStorage.setItem(INVITE_SESSION_KEY, fromLink);
      window.history.replaceState(window.history.state, "", `${window.location.pathname}${window.location.search}`);
      return fromLink;
    }
    return window.sessionStorage.getItem(INVITE_SESSION_KEY) || "";
  } catch {
    return "";
  }
}

function clearInviteToken() {
  try {
    window.sessionStorage.removeItem(INVITE_SESSION_KEY);
  } catch {
    // Storage may be unavailable in a restricted browser; the request still fails closed.
  }
}

async function request(path, options = {}) {
  const headers = { ...(options.body ? { "Content-Type": "application/json" } : {}), ...options.headers };
  const protectedHostedRoute = (
    path === "/api/profile"
    || path === "/api/fixtures"
    || path.startsWith("/api/fixtures/")
    || (path === "/api/review" && options.method === "POST")
  );
  if (protectedHostedRoute) {
    const token = inviteToken();
    if (token) headers.Authorization = `Bearer ${token}`;
  }
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 401) clearInviteToken();
    throw new Error(payload.detail || `Review service returned ${response.status}.`);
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
