import { defineConfig, devices } from '@playwright/test';

/**
 * E2E + feature-check scripts. Project name matches spec Metadata `{app}`.
 * Starts mock API and student dev server via concurrently when not already running.
 */
export default defineConfig({
  testDir: './tests',
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  workers: 1,
  reporter: 'list',
  timeout: 60_000,
  use: {
    baseURL: 'http://localhost:4200',
    trace: 'on-first-retry',
  },
  projects: [
    {
      name: 'student-portal',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: [
    {
      command: 'npm run mock-api',
      url: 'http://localhost:3000/api/v1/assessment/questions/',
      reuseExistingServer: true,
      timeout: 60_000,
      ignoreHTTPSErrors: true,
    },
    {
      command: 'npx ng serve student-portal',
      url: 'http://localhost:4200',
      reuseExistingServer: true,
      timeout: 180_000,
    },
  ],
});