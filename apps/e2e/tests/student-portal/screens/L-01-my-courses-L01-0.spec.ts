import { test, expect } from '@playwright/test';

/** Signs in dev learner; orientation redirect is OK — session is in memory for this tab. */
async function signInLearner(page: import('@playwright/test').Page): Promise<void> {
  await page.goto('/sign-in');
  await page.getByLabel('Email or CNIC').fill('learner@example.com');
  await page.getByLabel('Password').fill('Learner@123');
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.waitForURL(/\/orientation\//, { timeout: 15_000 });
}

test.describe('L01-0 — My Courses (L-01)', () => {
  test('Try/See: learner opens My Courses — header, cards, VUE, grade, action labels', async ({ page }) => {
    await signInLearner(page);
    const coursesResponse = page.waitForResponse(
      (res) => res.url().includes('/learners/me/courses') && res.status() === 200,
      { timeout: 30_000 },
    );
    await page.goto('/my-courses');
    await coursesResponse;

    await expect(page.getByRole('heading', { name: 'My Courses', level: 1 })).toBeVisible();
    await expect(page.getByText('Loading your courses')).toHaveCount(0);
    await expect(page.getByText('Sara Learner')).toBeVisible();

    await expect(page.getByRole('heading', { name: 'AI Foundations', level: 2 })).toBeVisible();
    await expect(page.getByText('Exam VUE-2201')).toBeVisible();
    await expect(page.getByText('Certificate: 70% or higher on the final assessment')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Begin Course' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Resume', exact: true })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Resume Course' })).toBeVisible();

    await expect(page.getByRole('progressbar')).toHaveCount(0);
  });

  test('R-L01-04: unauthenticated /my-courses redirects to sign-in', async ({ page }) => {
    await page.goto('/my-courses');
    await expect(page).toHaveURL(/\/sign-in/, { timeout: 10_000 });
    await expect(page.getByRole('heading', { name: 'Sign in' })).toBeVisible();
  });
});