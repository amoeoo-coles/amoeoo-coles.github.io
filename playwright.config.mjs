import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./TestWorkFlow/tests",
  timeout: 60000,
  webServer: {
    command: "python3 -m http.server 8765",
    cwd: ".",
    port: 8765,
    reuseExistingServer: true,
  },
  use: {
    baseURL: "http://127.0.0.1:8765",
    headless: true,
  },
});