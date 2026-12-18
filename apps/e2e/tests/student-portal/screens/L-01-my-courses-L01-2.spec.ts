import { test, expect } from '@playwright/test';

async function signInFirstLoginLearner(page: import('@playwright/test').Page): Promise<void> {
  await page.goto('/sign-in');
  await page.getByLabel('Email or CNIC').fill('learner@example.com');
  await page.getByLabel('Password').fill('Learner@123');
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.waitForURL(/\/orientation\//, { timeout: 15_000 });
}

test.describe('L01-2 — entry navigation (L-01)', () => {
  test('R-L01-02: orientation Go to My Courses lands on /my-courses', async ({ page }) => {
    await signInFirstLoginLearner(page);
    await page.goto('/orientation/start');
    await page.getByRole('button', { name: 'Go to My Courses' }).click();
    await expect(page).toHaveURL(/\/my-courses/, { timeout: 15_000 });
    await expect(page.getByRole('heading', { name: 'My Courses', level: 1 })).toBeVisible();
  });

  test('R-L01-03: returning learner sign-in lands on /my-courses', async ({ page }) => {
    await page.goto('/sign-in');
    await page.getByLabel('Email or CNIC').fill('returning@example.com');
    await page.getByLabel('Password').fill('Learner@123');
    await page.getByRole('button', { name: 'Sign in' }).click();
    await expect(page).toHaveURL(/\/my-courses/, { timeout: 15_000 });
    await expect(page.getByRole('heading', { name: 'My Courses', level: 1 })).toBeVisible();
  });

  test('R-L01-25/26: Begin Course opens course stub with course_entry_id', async ({ page }) => {
    await signInFirstLoginLearner(page);
    const first = page.waitForResponse(
      (res) => res.url().includes('/learners/me/courses') && res.status() === 200,
      { timeout: 30_000 },
    );
    await page.goto('/my-courses');
    await first;
    await page.getByRole('button', { name: 'Begin Course' }).click();
    await expect(page).toHaveURL(/\/course-entry\/entry-ai-foundations-1/, { timeout: 15_000 });
    await expect(page.getByText('Course entry: entry-ai-foundations-1')).toBeVisible();
  });
});