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

async function fillRegisterForm(
  page: Page,
  overrides: Partial<{
    fullName: string;
    cnic: string;
    email: string;
    mobile: string;
  }> = {},
): Promise<{ cnic: string; email: string }> {
  const cnic = overrides.cnic ?? uniqueCnic();
  const email = overrides.email ?? `e2e-${Date.now()}@example.com`;
  await page.getByLabel('Full name').fill(overrides.fullName ?? 'E2E Test Applicant');
  await page.getByLabel('CNIC').fill(cnic);
  await page.getByLabel('Email', { exact: true }).fill(email);
  if (overrides.mobile) await page.getByLabel('Mobile (optional)').fill(overrides.mobile);
  await pickRadio(page, 'Province / territory', 'Punjab');
  await pickRadio(page, 'Gender', 'Male');
  await pickRadio(page, 'Applicant segment', 'Student');
  await pickRadio(page, 'How did you hear about us?', 'Social media');
  return { cnic, email };
}

test.describe('A-01 Apply — Register', () => {
  test('default route shows apply shell in Browsing', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveURL(/\/apply\/register/);
    await expect(page.getByRole('heading', { name: 'Apply for the programme' })).toBeVisible();
    await expect(page.getByText('Application status')).toBeVisible();
    await expect(page.getByText('Not submitted')).toBeVisible();
    await expect(page.getByText('Register', { exact: true })).toBeVisible();
    await expect(page.getByRole('link', { name: 'Sign in' })).toBeVisible();
  });

  test('client validation blocks submit and focuses first invalid field', async ({ page }) => {
    await page.goto('/apply/register');
    await page.getByRole('button', { name: 'Submit application' }).click();
    await expect(page.getByText('This field is required').first()).toBeVisible();
    await expect(page.getByLabel('Full name')).toBeFocused();
  });

  test('valid registration succeeds and continues to Eligibility', async ({ page }) => {
    await page.route('**/api/v1/register/applicant/', async (route) => {
      await new Promise((r) => setTimeout(r, 400));
      await route.continue();
    });
    await page.goto('/apply/register');
    await fillRegisterForm(page);
    const registerResponse = page.waitForResponse(
      (res) => res.url().includes('/api/v1/register/applicant/') && res.request().method() === 'POST',
    );
    const submit = page.getByRole('button', { name: 'Submit application' });
    await submit.click();
    await expect(page.getByRole('button', { name: 'Submitting…' })).toBeDisabled();
    const res = await registerResponse;
    expect(res.status()).toBe(201);
    await expect(page).toHaveURL(/\/apply\/eligibility/);
    await expect(page.getByText('Registered')).toBeVisible();
  });

  test('duplicate CNIC shows server message on CNIC field', async ({ page, request }) => {
    const cnic = uniqueCnic();
    const email1 = `dup-a-${Date.now()}@example.com`;
    const body = {
      full_name: 'Seed Applicant',
      cnic,
      email: email1,
      mobile: '',
      province: 'Punjab',
      gender: 'Male',
      disability: '',
      segment: 'Student',
      heard_about: 'Social media',
    };
    const seed = await request.post('/api/v1/register/applicant/', { data: body });
    expect(seed.ok()).toBeTruthy();

    await page.goto('/apply/register');
    await fillRegisterForm(page, { cnic, email: `dup-b-${Date.now()}@example.com` });
    await page.getByRole('button', { name: 'Submit application' }).click();
    await expect(page.getByText('An application with this CNIC already exists.')).toBeVisible();
    await expect(page).toHaveURL(/\/apply\/register/);
  });

  test('server field errors clear when the user edits', async ({ page, request }) => {
    const cnic = uniqueCnic();
    const email = `clear-${Date.now()}@example.com`;
    await request.post('/api/v1/register/applicant/', {
      data: {
        full_name: 'Seed',
        cnic,
        email,
        mobile: '',
        province: 'Punjab',
        gender: 'Male',
        disability: '',
        segment: 'Student',
        heard_about: 'Social media',
      },
    });

    await page.goto('/apply/register');
    await fillRegisterForm(page, { cnic, email: `other-${Date.now()}@example.com` });
    await page.getByRole('button', { name: 'Submit application' }).click();
    await expect(page.getByText('An application with this CNIC already exists.')).toBeVisible();
    await page.getByLabel('CNIC').fill(uniqueCnic());
    await expect(page.getByText('An application with this CNIC already exists.')).toBeHidden();
  });

  test('Sign in link navigates to Sign in', async ({ page }) => {
    await page.goto('/apply/register');
    await page.getByRole('link', { name: 'Sign in' }).click();
    await expect(page).toHaveURL(/\/sign-in/);
  });

  test('reload after abandon shows empty Register form', async ({ page }) => {
    await page.goto('/apply/register');
    await page.getByLabel('Full name').fill('Abandoned draft');
    await page.getByLabel('CNIC').fill('35202-1111111-1');
    await page.reload();
    await expect(page.getByLabel('Full name')).toHaveValue('');
    await expect(page.getByLabel('CNIC')).toHaveValue('');
  });
});