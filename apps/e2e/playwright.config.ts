import { defineConfig, devices } from '@playwright/test';

const baseURLStudent = process.env.LMS_STUDENT_URL ?? 'http://localhost:4200';
const baseURLAdmin = process.env.LMS_ADMIN_URL ?? 'http://localhost:4201';

export default defineConfig({
  testDir: './specs',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'list',
  projects: [
    {
      name: 'student-portal',
      use: { ...devices['Desktop Chrome'], baseURL: baseURLStudent },
    },
    {
      name: 'admin-portal',
      use: { ...devices['Desktop Chrome'], baseURL: baseURLAdmin },
    },
  ],
});