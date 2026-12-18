import { test, expect } from '@playwright/test';

async function signInLearner(page: import('@playwright/test').Page): Promise<void> {
  await page.goto('/sign-in');
  await page.getByLabel('Email or CNIC').fill('learner@example.com');
  await page.getByLabel('Password').fill('Learner@123');
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.waitForURL(/\/orientation\//, { timeout: 15_000 });
}

async function openMyCoursesOnce(page: import('@playwright/test').Page): Promise<number> {
  let courseGets = 0;
  const onResponse = (res: import('@playwright/test').Response): void => {
    if (res.request().method() === 'GET' && res.url().includes('/learners/me/courses')) {
      courseGets += 1;
    }
  };
  page.on('response', onResponse);
  const first = page.waitForResponse(
    (res) => res.url().includes('/learners/me/courses') && res.status() === 200,
    { timeout: 30_000 },
  );
  await page.goto('/my-courses');
  await first;
  await expect(page.getByRole('button', { name: 'Refine' })).toBeVisible();
  await expect(page.getByText('Loading your courses')).toHaveCount(0);
  page.off('response', onResponse);
  return courseGets;
}

test.describe('L01-1 — Refine (L-01)', () => {
  test('Try/See: Refine filters and sorts without a second courses request', async ({ page }) => {
    await signInLearner(page);
    const getsAfterLoad = await openMyCoursesOnce(page);
    expect(getsAfterLoad).toBe(1);

    await page.getByRole('button', { name: 'Refine' }).click();
    await expect(page.getByRole('radiogroup', { name: 'Filter by status' })).toBeVisible();

    const refine = page.locator('.my-courses__refine');
    await refine.getByText('Done', { exact: true }).click();
    await expect(page.getByRole('heading', { name: 'ML Ops Essentials', level: 2 })).toBeVisible();
    await expect(page.getByRole('heading', { name: 'AI Foundations', level: 2 })).toHaveCount(0);

    let getsAfterFilter = 0;
    page.on('response', (res) => {
      if (res.request().method() === 'GET' && res.url().includes('/learners/me/courses')) getsAfterFilter += 1;
    });
    await refine.getByText('Title (A–Z)', { exact: true }).click();
    await refine.getByText('In-Progress', { exact: true }).click();
    await expect(page.getByRole('heading', { name: 'Data Literacy for Analysts', level: 2 })).toBeVisible();
    expect(getsAfterFilter).toBe(0);

    await refine.getByText('Upgraded', { exact: true }).click();
    await expect(page.getByText('No courses match your filter.')).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Data Literacy for Analysts', level: 2 })).toHaveCount(0);
  });
});