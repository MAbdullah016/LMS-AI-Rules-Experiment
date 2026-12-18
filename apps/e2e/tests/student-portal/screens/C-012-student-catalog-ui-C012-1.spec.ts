import { test, expect } from '@playwright/test';

test.describe('C012-1 — Course catalog detail (C-012)', () => {
  test('Try/See: View from list — detail fields, back link, Apply with course_id', async ({
    page,
  }) => {
    await page.goto('/courses');
    await expect(page.getByRole('heading', { name: 'Course catalog', level: 1 })).toBeVisible();

    const detailResponse = page.waitForResponse(
      (res) =>
        res.url().includes('/catalog/courses/1') &&
        res.request().method() === 'GET' &&
        res.status() === 200,
      { timeout: 30_000 },
    );
    await page.getByRole('button', { name: 'View' }).first().click();
    await detailResponse;

    await expect(page).toHaveURL(/\/courses\/1/, { timeout: 10_000 });
    await expect(page.getByText('Loading course')).toHaveCount(0);
    await expect(
      page.getByRole('heading', {
        name: 'Microsoft Azure Administrator (AZ-104)',
        level: 1,
      }),
    ).toBeVisible();
    await expect(page.getByText('Prepare for the Azure administrator certification.')).toBeVisible();
    await expect(page.getByText('Exam AZ-104')).toBeVisible();
    await expect(page.getByText('700/1000')).toBeVisible();
    await expect(page.getByRole('link', { name: 'Back to course catalog' })).toBeVisible();

    await page.getByRole('button', { name: 'Apply' }).click();
    await expect(page).toHaveURL(/\/apply\/register\?course_id=1/, { timeout: 10_000 });
  });

  test('R-C01-02: guest opens /courses/:courseId directly without sign-in', async ({ page }) => {
    const detailResponse = page.waitForResponse(
      (res) => res.url().includes('/catalog/courses/2') && res.status() === 200,
      { timeout: 30_000 },
    );
    await page.goto('/courses/2');
    await detailResponse;

    await expect(page.getByRole('heading', { name: 'Sign in', level: 1 })).toHaveCount(0);
    await expect(
      page.getByRole('heading', { name: 'AWS Solutions Architect Associate', level: 1 }),
    ).toBeVisible();
  });

  test('R-C01-19: unpublished id shows not available without draft body', async ({ page }) => {
    await page.goto('/courses/3');
    await expect(page.getByText('This course is not available.')).toBeVisible({ timeout: 15_000 });
    await expect(page.getByText('Internal draft track')).toHaveCount(0);
  });
});