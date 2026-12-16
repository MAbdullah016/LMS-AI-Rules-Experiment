/**
 * Feature-check exam for A02-0 API rows (QA-20–23).
 */
import assert from 'node:assert/strict';
import { after, before, describe, it } from 'node:test';
import { existsSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { dispatch, issueTokenPair } from './testRouter';
import { loadApplicants, saveApplicants } from './applicantStore';
import './index';

const APPLICANTS_FILE = join(process.cwd(), 'backend', 'applicants.json');
const ELIGIBILITY_PATH = '/api/v1/applicants/eligibility/';

describe('A02-0 feature-check — eligibility GET API', () => {
  before(() => {
    if (existsSync(APPLICANTS_FILE)) rmSync(APPLICANTS_FILE);
  });

  after(() => {
    if (existsSync(APPLICANTS_FILE)) rmSync(APPLICANTS_FILE);
  });

  const body = {
    full_name: 'A02 Feature Check',
    cnic: '35202-6060606-0',
    email: 'fc-eligibility@example.com',
    mobile: '',
    province: 'Punjab',
    gender: 'Female',
    disability: '',
    segment: 'Student',
    heard_about: 'Social media',
  };

  function bearer(access: string) {
    return { headers: { authorization: `Bearer ${access}` } };
  }

  it('GET eligibility after register returns 200 eligible + REGISTERED (exam QA-20)', async () => {
    const reg = await dispatch('POST', '/api/v1/register/applicant/', { body, headers: {} });
    assert.equal(reg.status, 201);
    const token = String((reg.body as Record<string, unknown>)['access']);
    const res = await dispatch('GET', ELIGIBILITY_PATH, bearer(token));
    assert.equal(res.status, 200);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['eligible'], true);
    assert.equal(data['application_status'], 'REGISTERED');
  });

  it('GET eligibility with eligible false returns NOT_ELIGIBLE body (exam QA-21)', async () => {
    const reg = await dispatch('POST', '/api/v1/register/applicant/', {
      body: { ...body, cnic: '35202-7070707-1', email: 'fc-ineligible@example.com' },
      headers: {},
    });
    assert.equal(reg.status, 201);
    const regData = reg.body as Record<string, unknown>;
    const applicantId = Number(regData['applicant_id']);
    const token = String(regData['access']);
    const db = loadApplicants();
    const i = db.applicants.findIndex((a) => a.applicant_id === applicantId);
    db.applicants[i] = { ...db.applicants[i]!, eligible: false };
    saveApplicants(db);

    const res = await dispatch('GET', ELIGIBILITY_PATH, bearer(token));
    assert.equal(res.status, 200);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['eligible'], false);
    assert.equal(data['application_status'], 'NOT_ELIGIBLE');
    assert.equal(typeof data['reason'], 'string');
    assert.ok(data['notified_via'] === 'EMAIL' || data['notified_via'] === 'SMS');
  });

  it('GET eligibility returns 403 FORBIDDEN for user token (exam QA-22)', async () => {
    const { access } = issueTokenPair('user', 42);
    const res = await dispatch('GET', ELIGIBILITY_PATH, bearer(access));
    assert.equal(res.status, 403);
    assert.equal((res.body as Record<string, unknown>)['code'], 'FORBIDDEN');
  });

  it('GET eligibility returns 401 without token (exam QA-23)', async () => {
    const res = await dispatch('GET', ELIGIBILITY_PATH, { headers: {} });
    assert.equal(res.status, 401);
    assert.equal((res.body as Record<string, unknown>)['code'], 'UNAUTHORIZED');
  });
});