import { defineConfig, devices } from "@playwright/test";

const frontendPort = Number(process.env.SEALGUARD_TEST_WEB_PORT ?? 3100);
const backendPort = Number(process.env.SEALGUARD_TEST_API_PORT ?? 8100);
const baseURL = `http://127.0.0.1:${frontendPort}`;
const apiURL = `http://127.0.0.1:${backendPort}`;
const browser = process.env.PLAYWRIGHT_CHANNEL;
const python = process.env.SEALGUARD_TEST_PYTHON ?? "python";

export default defineConfig({
  testDir: "./e2e",
  workers: 1,
  forbidOnly: Boolean(process.env.CI),
  use: { baseURL, trace: "retain-on-failure" },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"], channel: browser } },
    { name: "mobile", use: { ...devices["Pixel 7"], channel: browser } },
  ],
  webServer: [
    {
      command: `"${python}" -m uvicorn app.main:app --host 127.0.0.1 --port ${backendPort}`,
      cwd: "../backend",
      url: `${apiURL}/health`,
      timeout: 60_000,
    },
    {
      command: `npm run start -- --port ${frontendPort}`,
      url: baseURL,
      env: { SEALGUARD_API_URL: apiURL },
      timeout: 60_000,
    },
  ],
});
