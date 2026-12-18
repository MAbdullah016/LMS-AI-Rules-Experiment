import { test, expect } from '@playwright/test';

test('student-portal dev server responds', async ({ page }) => {
  await page.goto('/sign-in');
  await expect(page.getByRole('heading', { name: 'Sign in' })).toBeVisible();
});