import { defineConfig, devices } from "@playwright/test";

const baseURL = process.env.KITN_ASTRO_BASE_URL || "http://127.0.0.1:4321";

export default defineConfig({
  testDir: "./tests/e2e",
  testMatch: "astro-site.spec.js",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [["list"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    ...devices["Desktop Chrome"]
  },
  projects: [{ name: "astro-chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: process.env.KITN_ASTRO_BASE_URL ? undefined : {
    command: "npm --prefix web run preview -- --host 127.0.0.1",
    url: baseURL,
    reuseExistingServer: !process.env.CI,
    timeout: 30_000
  }
});
