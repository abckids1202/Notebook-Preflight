import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { getFixture, getFixtures, getHealth, getProfile, reviewSubmission } from "./api.js";

beforeEach(() => {
  window.sessionStorage.clear();
  window.history.replaceState({}, "", "/");
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: true, json: async () => ({ ok: true }) }));
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("API access", () => {
  it("consumes an invite from the URL fragment and sends it only to protected hosted routes", async () => {
    window.history.replaceState({}, "", "/#invite=sample-token");
    await getHealth();
    expect(fetch.mock.calls[0][0]).toBe("/api/health");
    expect(fetch.mock.calls[0][1].headers.Authorization).toBeUndefined();
    await getProfile();
    await getFixtures();
    await getFixture("SYN-001");
    await reviewSubmission({ fixture_case_id: "SYN-001" });
    expect(fetch.mock.calls.slice(1).map(([, options]) => options.headers.Authorization)).toEqual([
      "Bearer sample-token", "Bearer sample-token", "Bearer sample-token", "Bearer sample-token",
    ]);
    expect(window.location.hash).toBe("");
    expect(window.sessionStorage.getItem("notebook-preflight-invite-v1")).toBe("sample-token");
  });

  it("does not add an authorization header to protected routes without an invite", async () => {
    await reviewSubmission({ fixture_case_id: "SYN-001" });
    expect(fetch.mock.calls[0][1].headers.Authorization).toBeUndefined();
    await getProfile();
    await getFixtures();
    await getFixture("SYN-001");
    expect(fetch.mock.calls.slice(1).every(([, options]) => options.headers.Authorization === undefined)).toBe(true);
  });

  it("clears an expired invite after an unauthorized protected route response", async () => {
    window.sessionStorage.setItem("notebook-preflight-invite-v1", "expired-token");
    fetch.mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({ detail: "Expired invite." }) });
    await expect(getProfile()).rejects.toThrow("Expired invite.");
    expect(window.sessionStorage.getItem("notebook-preflight-invite-v1")).toBeNull();
  });
});
