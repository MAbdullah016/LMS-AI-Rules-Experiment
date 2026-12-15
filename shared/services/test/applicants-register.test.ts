import assert from 'node:assert/strict';
import { after, before, describe, it } from 'node:test';
import { existsSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { dispatch } from './testRouter';
import './index';

const APPLICANTS_FILE = join(process.cwd(), 'backend', 'applicants.json');

describe('POST register applicant (mock router)', () => {
  before(() => {
    if (existsSync(APPLICANTS_FILE)) rmSync(APPLICANTS_FILE);
  });

  after(() => {
    if (existsSync(APPLICANTS_FILE)) rmSync(APPLICANTS_FILE);
  });

  const body = {
    full_name: 'Test User',
    cnic: '35202-9999999-9',
    email: 'register-test@example.com',
    mobile: '',
    province: 'Punjab',
    gender: 'Male',
    disability: '',
    segment: 'Student',
    heard_about: 'Other',
  };

  it('registers on /api/v1/register/applicant/', async () => {
    const res = await dispatch('POST', '/api/v1/register/applicant/', { body, headers: {} });
    assert.equal(res.status, 201);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['application_status'], 'REGISTERED');
    assert.equal(typeof data['access'], 'string');
    assert.equal(data['user_id'], data['applicant_id']);
  });

  it('returns DUPLICATE_CNIC for repeated CNIC', async () => {
    const res = await dispatch('POST', '/api/v1/register/applicant/', { body, headers: {} });
    assert.equal(res.status, 409);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['code'], 'DUPLICATE_CNIC');
  });

  it('returns VALIDATION_FAILED for invalid body', async () => {
    const res = await dispatch('POST', '/api/v1/register/applicant/', {
      body: { ...body, cnic: 'bad' },
      headers: {},
    });
    assert.equal(res.status, 422);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['code'], 'VALIDATION_FAILED');
    assert.ok(data['field_errors']);
  });

  it('returns DUPLICATE_EMAIL for repeated email', async () => {
    const res = await dispatch('POST', '/api/v1/register/applicant/', {
      body: { ...body, cnic: '35202-8888888-8', email: body.email },
      headers: {},
    });
    assert.equal(res.status, 409);
    assert.equal((res.body as Record<string, unknown>)['code'], 'DUPLICATE_EMAIL');
  });

  it('returns DUPLICATE_MOBILE for repeated mobile', async () => {
    const mobileBody = { ...body, cnic: '35202-7777777-7', email: 'mobile-dup@example.com', mobile: '0300-1111111' };
    await dispatch('POST', '/api/v1/register/applicant/', { body: mobileBody, headers: {} });
    const res = await dispatch('POST', '/api/v1/register/applicant/', {
      body: { ...mobileBody, cnic: '35202-6666666-6', email: 'mobile-dup2@example.com' },
      headers: {},
    });
    assert.equal(res.status, 409);
    assert.equal((res.body as Record<string, unknown>)['code'], 'DUPLICATE_MOBILE');
  });
});