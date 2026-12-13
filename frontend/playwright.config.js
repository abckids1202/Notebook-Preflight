import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  reporter: "list",
  outputDir: "./test-results",
  use: {
    baseURL: "http://127.0.0.1:5173",
    browserName: "chromium",
    headless: true,
    // The hosted-mode E2E server uses a temporary, untrusted loopback certificate.
    // This permits testing the HTTPS-origin/browser flow; it does not verify certificate trust.
    ignoreHTTPSErrors: true,
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: "python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --no-access-log",
      cwd: "..",
      url: "http://127.0.0.1:8000/api/ready",
      reuseExistingServer: false,
      timeout: 30_000,
    },
    {
      command: "python tools/validation/run_hosted_e2e_server.py",
      cwd: "..",
      url: "http://127.0.0.1:8001/api/ready",
      reuseExistingServer: false,
      timeout: 30_000,
    },
    {
      command: "npm run dev -- --host 127.0.0.1",
      cwd: ".",
      url: "http://127.0.0.1:5173",
      reuseExistingServer: false,
      timeout: 30_000,
    },
    {
      command: "npm run dev -- --host 127.0.0.1 --port 5174",
      cwd: ".",
      url: "https://127.0.0.1:5174",
      reuseExistingServer: false,
      timeout: 30_000,
      ignoreHTTPSErrors: true,
      env: { ...process.env, NOTEBOOK_PREFLIGHT_E2E_HOSTED: "1" },
    },
  ],
});
