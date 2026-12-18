import { test, expect } from '@playwright/test';

test.describe('C012-0 — Course catalog list (C-012)', () => {
  test('Try/See: guest opens /courses — heading, published cards, Apply with course_id', async ({
    page,
  }) => {
    const catalogResponse = page.waitForResponse(
      (res) => res.url().includes('/catalog/courses') && res.status() === 200,
      { timeout: 30_000 },
    );
    await page.goto('/courses');
    await catalogResponse;

    await expect(page.getByRole('heading', { name: 'Course catalog', level: 1 })).toBeVisible();
    await expect(page.getByText('Loading courses')).toHaveCount(0);

    await expect(
      page.getByRole('heading', { name: 'Microsoft Azure Administrator (AZ-104)', level: 2 }),
    ).toBeVisible();
    await expect(page.getByText('Exam AZ-104')).toBeVisible();
    await expect(page.getByText('700/1000')).toBeVisible();

    await page.getByRole('button', { name: 'Apply' }).first().click();
    await expect(page).toHaveURL(/\/apply\/register\?course_id=1/, { timeout: 10_000 });
  });

  test('R-C01-01 / R-C01-03: catalog list does not require sign-in', async ({ page }) => {
    await page.goto('/courses');
    await expect(page).toHaveURL(/\/courses/, { timeout: 10_000 });
    await expect(page.getByRole('heading', { name: 'Course catalog', level: 1 })).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Sign in', level: 1 })).toHaveCount(0);
  });
});