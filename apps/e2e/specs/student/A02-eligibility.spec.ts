import { expect, test, type Page } from '@playwright/test';

function uniqueCnic(): string {
  const n = String(Date.now()).slice(-7).padStart(7, '0');
  return `35202-${n}-1`;
}

async function pickRadio(page: Page, groupLabel: string, optionLabel: string): Promise<void> {
  const group = page
    .locator('.rc')
    .filter({ has: page.locator('.rc__label', { hasText: groupLabel }) });
  await group.getByRole('button').click();
  await group.locator('.rc-option').filter({ has: page.getByText(optionLabel, { exact: true }) }).click();
}

async function registerApplicant(page: Page): Promise<void> {
  await page.goto('/apply/register');
  const cnic = uniqueCnic();
  const email = `e2e-elig-${Date.now()}@example.com`;
  await page.getByLabel('Full name').fill('E2E Eligibility');
  await page.getByLabel('CNIC').fill(cnic);
  await page.getByLabel('Email', { exact: true }).fill(email);
  await pickRadio(page, 'Province / territory', 'Punjab');
  await pickRadio(page, 'Gender', 'Male');
  await pickRadio(page, 'Applicant segment', 'Student');
  await pickRadio(page, 'How did you hear about us?', 'Social media');
  await page.getByRole('button', { name: 'Submit application' }).click();
  await expect(page).toHaveURL(/\/apply\/eligibility/);
}

test.describe('A-02 Apply — Eligibility', () => {
  test('after registration shows loading then eligible and Registered badge', async ({ page }) => {
    await registerApplicant(page);
    await expect(page.getByText('Eligible.')).toBeVisible();
    await expect(page.getByText('Registered')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Continue to create password' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Start needs assessment' })).toHaveCount(0);
  });

  test('eligible continue navigates to create password', async ({ page }) => {
    await registerApplicant(page);
    await expect(page.getByText('Eligible.')).toBeVisible();
    await page.getByRole('button', { name: 'Continue to create password' }).click();
    await expect(page).toHaveURL(/\/apply\/create-password/);
  });

  test('without applicant session eligibility redirects to register', async ({ page }) => {
    await page.goto('/apply/eligibility');
    await expect(page).toHaveURL(/\/apply\/register/);
  });

  test('not eligible shows reason without continue or reassessment', async ({ page }) => {
    await page.route('**/api/v1/applicants/eligibility/', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          eligible: false,
          application_status: 'NOT_ELIGIBLE',
          reason: 'E2E verification failed.',
          notified_via: 'EMAIL',
        }),
      });
    });
    await registerApplicant(page);
    await expect(page.getByText('Not eligible.', { exact: false })).toBeVisible();
    await expect(page.getByText('E2E verification failed.')).toBeVisible();
    await expect(page.getByText('notification by email', { exact: false })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Continue to create password' })).toHaveCount(0);
    await expect(page.getByRole('button', { name: 'Start needs assessment' })).toHaveCount(0);
  });

  test('load failure shows Try again then recovers', async ({ page }) => {
    let fail = true;
    await page.route('**/api/v1/applicants/eligibility/', async (route) => {
      if (fail) {
        fail = false;
        await route.abort('failed');
        return;
      }
      await route.continue();
    });
    await registerApplicant(page);
    await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible();
    await page.getByRole('button', { name: 'Try again' }).click();
    await expect(page.getByText('Eligible.')).toBeVisible();
  });
});