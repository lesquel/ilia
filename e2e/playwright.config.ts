import path from 'node:path';

import { defineConfig, devices } from '@playwright/test';

import { baseURL } from './src/env';

const authDir = path.join(__dirname, '.auth');

export default defineConfig({
  testDir: './specs',
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 2 : undefined,
  timeout: 60_000,
  expect: { timeout: 15_000 },
  reporter: [['list'], ['html', { open: 'never', outputFolder: 'playwright-report' }]],
  globalSetup: require.resolve('./global-setup'),
  use: {
    baseURL,
    locale: 'es-EC',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    viewport: { width: 1280, height: 800 },
  },
  projects: [
    {
      name: 'guest',
      testMatch: /public\.spec\.ts|auth\.spec\.ts|role-boundaries\.spec\.ts/,
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'student',
      testMatch: /student\.spec\.ts|catalog\.spec\.ts|enrollment\.spec\.ts|account\.spec\.ts/,
      use: {
        ...devices['Desktop Chrome'],
        storageState: path.join(authDir, 'student.json'),
      },
    },
    {
      name: 'instructor',
      testMatch: /instructor\.spec\.ts/,
      use: {
        ...devices['Desktop Chrome'],
        storageState: path.join(authDir, 'instructor.json'),
      },
    },
    {
      name: 'admin',
      testMatch: /admin\.spec\.ts/,
      use: {
        ...devices['Desktop Chrome'],
        storageState: path.join(authDir, 'admin.json'),
      },
    },
  ],
  outputDir: 'test-results',
});
