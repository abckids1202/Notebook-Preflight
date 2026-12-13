import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";

async function loadNetworkFixture(page) {
  const chooser = page.getByRole("combobox", { name: "Choose a synthetic example" });
  await chooser.fill("SYN-019");
  await expect(page.getByRole("option", { name: /SYN-019/ })).toBeVisible();
  await chooser.press("ArrowDown");
  await chooser.press("Enter");
  await page.getByRole("button", { name: "Load fixture" }).click();
  await expect(page.getByText(/SYN-019 loaded as a synthetic practice case/)).toBeVisible();
}

async function assertNoHorizontalOverflow(page) {
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBe(0);
}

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

test("local synthetic review supports dispositions and both report exports", async ({ page }) => {
  const pageErrors = [];
  const consoleErrors = [];
  const nonLoopbackRequests = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });
  page.on("request", (request) => {
    if (!["127.0.0.1", "localhost"].includes(new URL(request.url()).hostname)) {
      nonLoopbackRequests.push(request.url());
    }
  });

  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto("/");
  await expect(page).toHaveTitle("Notebook Preflight");
  await expect(page.getByRole("heading", { name: "Choose what to review" })).toBeVisible();
  await assertAccessible(page);
  await page.screenshot({ path: path.join(os.tmpdir(), "notebook-preflight-e2e-desktop-setup.png"), fullPage: false });
  await loadNetworkFixture(page);
  await page.getByRole("button", { name: "Run checks" }).click();

  const resultsHeading = page.getByRole("heading", { name: "Your review" });
  await expect(resultsHeading).toBeFocused();
  await expect(page.getByText("Notebook cells were read as data only. The app did not execute them.")).toBeVisible();
  await assertAccessible(page);

  const networkCard = page.locator(".finding-card").filter({
    has: page.getByRole("heading", { name: "Visible network request" }),
  });
  await expect(networkCard).toContainText("Needs coach review");
  await networkCard.getByLabel("Coach decision for Visible network request").selectOption("dismissed");
  await networkCard.getByLabel("Review note for Visible network request").fill("Reviewed synthetic signal");
  await page.screenshot({ path: path.join(os.tmpdir(), "notebook-preflight-e2e-findings.png"), fullPage: true });

  await page.getByRole("button", { name: "Continue to export" }).click();
  await expect(page.getByRole("heading", { name: "Take your review with you" })).toBeFocused();
  await assertAccessible(page);

  const jsonDownloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export JSON" }).click();
  const jsonDownload = await jsonDownloadPromise;
  expect(jsonDownload.suggestedFilename()).toBe("notebook-preflight-report.json");
  const jsonText = await fs.readFile(await jsonDownload.path(), "utf8");
  const json = JSON.parse(jsonText);
  const networkFinding = json.findings.find((finding) => finding.check_name === "Visible network request");
  expect(json.notebook_executed).toBe(false);
  expect(json.customer_validation_evidence).toBe(false);
  expect(json.ai_status).toBe("not_requested");
  expect(networkFinding.coach_decision).toBe("dismissed");
  expect(networkFinding.coach_note).toBe("Reviewed synthetic signal");
  expect(json.limitations.join(" ")).toContain("does not prove safety, compliance, successful execution, or absence of leakage");

  const htmlDownloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: /Print-friendly report/ }).click();
  const htmlDownload = await htmlDownloadPromise;
  expect(htmlDownload.suggestedFilename()).toBe("notebook-preflight-report.html");
  const htmlText = await fs.readFile(await htmlDownload.path(), "utf8");
  expect(htmlText).toContain("Reviewed synthetic signal");
  expect(htmlText).toContain("Notebook executed: no.");
  expect(htmlText).toContain("This profile is synthetic");
  expect(htmlText).toContain("Customer demand not validated");

  expect(pageErrors).toEqual([]);
  expect(consoleErrors).toEqual([]);
  expect(nonLoopbackRequests).toEqual([]);
});

test("local demo remains usable without horizontal overflow at a mobile viewport", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page).toHaveTitle("Notebook Preflight");
  await expect(page.getByRole("heading", { name: "Choose what to review" })).toBeVisible();
  await assertNoHorizontalOverflow(page);
  await assertAccessible(page);

  await loadNetworkFixture(page);
  await assertNoHorizontalOverflow(page);
  await page.getByRole("button", { name: "Run checks" }).click();
  await expect(page.getByRole("heading", { name: "Your review" })).toBeFocused();
  await assertNoHorizontalOverflow(page);
  await assertAccessible(page);
  await page.screenshot({ path: path.join(os.tmpdir(), "notebook-preflight-e2e-mobile.png"), fullPage: false });

  await page.getByRole("button", { name: "Continue to export" }).click();
  await expect(page.getByRole("heading", { name: "Take your review with you" })).toBeFocused();
  await assertNoHorizontalOverflow(page);
  await assertAccessible(page);
});
