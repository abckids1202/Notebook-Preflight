import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { createHmac, randomBytes } from "node:crypto";
import fs from "node:fs/promises";

const hostedUrl = "https://127.0.0.1:5174";
const signingKey = "local-e2e-only-signing-key-not-a-secret-2026";

async function assertAccessible(page) {
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22a", "wcag22aa"])
    .analyze();
  expect(results.violations.map(({ id, impact, help, nodes }) => ({
    id,
    impact,
    help,
    elements: nodes.map(({ target, failureSummary }) => ({ target, failureSummary })),
  }))).toEqual([]);
}

function makeTestInvite() {
  const issued = Math.floor(Date.now() / 1000);
  const payload = {
    v: 1,
    aud: "notebook-preflight-review",
    scope: "review",
    iat: issued,
    exp: issued + 600,
    nonce: randomBytes(12).toString("base64url"),
  };
  const encoded = Buffer.from(JSON.stringify(payload)).toString("base64url");
  const signature = createHmac("sha256", signingKey).update(encoded, "ascii").digest("base64url");
  return `v1.${encoded}.${signature}`;
}

async function loadNetworkFixture(page) {
  const chooser = page.getByRole("combobox", { name: "Choose a synthetic example" });
  await chooser.fill("SYN-019");
  await expect(page.getByRole("option", { name: /SYN-019/ })).toBeVisible();
  await chooser.press("ArrowDown");
  await chooser.press("Enter");
  await page.getByRole("button", { name: "Load fixture" }).click();
  await expect(page.getByText(/SYN-019 loaded as a synthetic practice case/)).toBeVisible();
}

test("hosted UI requires a valid invite and hides local-file review", async ({ page }) => {
  const unauthorized = [];
  page.on("response", (response) => {
    if (response.url().endsWith("/api/profile")) unauthorized.push(response.status());
  });

  await page.goto(hostedUrl);
  await expect(page.getByRole("heading", { name: "Invite required" })).toBeVisible();
  await expect(page.getByRole("alert")).toContainText("valid invite link is required");
  await expect(page.locator('input[type="file"]')).toHaveCount(0);
  expect(unauthorized).toContain(401);

  await page.goto(`${hostedUrl}/#invite=invalid-test-token`);
  await expect(page.getByRole("heading", { name: "Invite required" })).toBeVisible();
  await expect(page.locator('input[type="file"]')).toHaveCount(0);
  expect(unauthorized.filter((status) => status === 401).length).toBeGreaterThanOrEqual(2);
});

test("valid hosted invite completes exact-fixture review and both exports", async ({ page }) => {
  const token = makeTestInvite();
  const browserErrors = [];
  const externalRequests = [];
  const authByPath = new Map();

  page.on("pageerror", (error) => browserErrors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") browserErrors.push(message.text());
  });
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (!["127.0.0.1", "localhost"].includes(url.hostname)) externalRequests.push(request.url());
    if (url.pathname.startsWith("/api/")) {
      request.allHeaders().then((headers) => authByPath.set(url.pathname, headers.authorization || ""));
    }
    expect(request.url()).not.toContain(token);
  });

  const healthResponsePromise = page.waitForResponse((response) => response.url().endsWith("/api/health"));
  await page.goto(`${hostedUrl}/#invite=${token}`);
  await expect(page.getByRole("heading", { name: "Choose what to review" })).toBeVisible();
  await expect(page.getByText("Invite-only demo")).toBeVisible();
  await expect(page.locator('input[type="file"]')).toHaveCount(0);
  await expect(page.getByText("AI assistance is off")).toBeVisible();
  await assertAccessible(page);
  await expect.poll(() => page.evaluate(() => window.location.hash)).toBe("");
  await expect.poll(() => page.evaluate(() => sessionStorage.getItem("notebook-preflight-invite-v1"))).toBe(token);

  const healthResponse = await healthResponsePromise;
  const health = await healthResponse.json();
  expect(health.hosted_demo).toBe(true);
  expect(health.ai_configured).toBe(false);

  await loadNetworkFixture(page);
  await page.getByRole("button", { name: "Run checks" }).click();
  await expect(page.getByRole("heading", { name: "Your review" })).toBeVisible();
  await assertAccessible(page);

  const networkCard = page.locator(".finding-card").filter({
    has: page.getByRole("heading", { name: "Visible network request" }),
  });
  await expect(networkCard).toContainText("Needs coach review");
  await networkCard.getByLabel("Coach decision for Visible network request").selectOption("dismissed");
  await networkCard.getByLabel("Review note for Visible network request").fill("Hosted synthetic review note");
  await page.getByRole("button", { name: "Continue to export" }).click();
  await assertAccessible(page);

  const jsonDownloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export JSON" }).click();
  const jsonDownload = await jsonDownloadPromise;
  const json = JSON.parse(await fs.readFile(await jsonDownload.path(), "utf8"));
  const finding = json.findings.find((item) => item.check_name === "Visible network request");
  expect(json.notebook_executed).toBe(false);
  expect(json.ai_status).toBe("not_requested");
  expect(finding.coach_decision).toBe("dismissed");
  expect(finding.coach_note).toBe("Hosted synthetic review note");

  const htmlDownloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: /Print-friendly report/ }).click();
  const htmlDownload = await htmlDownloadPromise;
  const html = await fs.readFile(await htmlDownload.path(), "utf8");
  expect(html).toContain("Hosted synthetic review note");
  expect(html).toContain("Notebook executed: no.");
  expect(html).toContain("Customer demand not validated");

  await expect.poll(() => authByPath.get("/api/profile")).toBe(`Bearer ${token}`);
  await expect.poll(() => authByPath.get("/api/fixtures")).toBe(`Bearer ${token}`);
  await expect.poll(() => authByPath.get("/api/fixtures/SYN-019")).toBe(`Bearer ${token}`);
  await expect.poll(() => authByPath.get("/api/review")).toBe(`Bearer ${token}`);
  await expect.poll(() => authByPath.get("/api/health")).toBe("");
  expect(browserErrors).toEqual([]);
  expect(externalRequests).toEqual([]);
});
