import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import basicSsl from "@vitejs/plugin-basic-ssl";

const hostedE2e = process.env.NOTEBOOK_PREFLIGHT_E2E_HOSTED === "1";

export default defineConfig({
  plugins: [react(), ...(hostedE2e ? [basicSsl({ name: "notebook-preflight-hosted-e2e", domains: ["127.0.0.1"] })] : [])],
  server: {
    host: "127.0.0.1",
    port: 5173,
    strictPort: true,
    proxy: {
      "/api": hostedE2e ? "http://127.0.0.1:8001" : "http://127.0.0.1:8000",
    },
  },
  test: {
    environment: "jsdom",
    setupFiles: "./src/testSetup.js",
    include: ["src/**/*.test.{js,jsx}"],
    clearMocks: true,
    testTimeout: 15000,
  },
});
