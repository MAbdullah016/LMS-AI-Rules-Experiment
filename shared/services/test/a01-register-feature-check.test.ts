/**
 * Feature-check exam for A01-0 API rows (not the builder's applicants-register.test.ts).
 */
import assert from 'node:assert/strict';
import { after, before, describe, it } from 'node:test';
import { existsSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { dispatch } from './testRouter';
import './index';

const APPLICANTS_FILE = join(process.cwd(), 'backend', 'applicants.json');

describe('A01-0 feature-check — register applicant API', () => {
  before(() => {
    if (existsSync(APPLICANTS_FILE)) rmSync(APPLICANTS_FILE);
  });

  after(() => {
    if (existsSync(APPLICANTS_FILE)) rmSync(APPLICANTS_FILE);
  });

  const body = {
    full_name: 'Feature Check User',
    cnic: '35202-1234567-9',
    email: 'fc-register@example.com',
    mobile: '0300-1234567',
    province: 'Punjab',
    gender: 'Male',
    disability: '',
    segment: 'Student',
    heard_about: 'Social media',
  };

  it('POST /api/v1/register/applicant/ returns 201 with user_id (exam QA-08)', async () => {
    const res = await dispatch('POST', '/api/v1/register/applicant/', { body, headers: {} });
    assert.equal(res.status, 201);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['application_status'], 'REGISTERED');
    assert.equal(data['user_id'], data['applicant_id']);
  });

  it('POST legacy /api/v1/applicants/ returns 201 (exam QA-11)', async () => {
    const legacyBody = { ...body, cnic: '35202-2222222-2', email: 'legacy-fc@example.com', mobile: '' };
    const res = await dispatch('POST', '/api/v1/applicants/', { body: legacyBody, headers: {} });
    assert.equal(res.status, 201);
    const data = res.body as Record<string, unknown>;
    assert.equal(typeof data['user_id'], 'number');
  });

  it('409 DUPLICATE_CNIC on register/applicant (exam QA-09)', async () => {
    const res = await dispatch('POST', '/api/v1/register/applicant/', { body, headers: {} });
    assert.equal(res.status, 409);
    assert.equal((res.body as Record<string, unknown>)['code'], 'DUPLICATE_CNIC');
  });

  it('422 VALIDATION_FAILED (exam QA-10)', async () => {
    const res = await dispatch('POST', '/api/v1/register/applicant/', {
      body: { ...body, cnic: 'not-a-cnic' },
      headers: {},
    });
    assert.equal(res.status, 422);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['code'], 'VALIDATION_FAILED');
    assert.ok(data['field_errors']);
  });

  it('409 DUPLICATE_EMAIL (exam QA-12)', async () => {
    const res = await dispatch('POST', '/api/v1/register/applicant/', {
      body: { ...body, cnic: '35202-3333333-3', email: body.email },
      headers: {},
    });
    assert.equal(res.status, 409);
    assert.equal((res.body as Record<string, unknown>)['code'], 'DUPLICATE_EMAIL');
  });

  it('409 DUPLICATE_MOBILE (exam QA-13)', async () => {
    await dispatch('POST', '/api/v1/register/applicant/', {
      body: { ...body, cnic: '35202-4444444-4', email: 'mobile-fc@example.com' },
      headers: {},
    });
    const res = await dispatch('POST', '/api/v1/register/applicant/', {
      body: { ...body, cnic: '35202-5555555-5', email: 'mobile-fc2@example.com' },
      headers: {},
    });
    assert.equal(res.status, 409);
    assert.equal((res.body as Record<string, unknown>)['code'], 'DUPLICATE_MOBILE');
  });
});