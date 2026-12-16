import assert from 'node:assert/strict';
import { after, before, describe, it } from 'node:test';
import { existsSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { dispatch, issueTokenPair } from './testRouter';
import { loadApplicants, saveApplicants } from './applicantStore';
import './index';

const APPLICANTS_FILE = join(process.cwd(), 'backend', 'applicants.json');
const ELIGIBILITY_PATH = '/api/v1/applicants/eligibility/';

describe('GET applicants eligibility (mock router)', () => {
  before(() => {
    if (existsSync(APPLICANTS_FILE)) rmSync(APPLICANTS_FILE);
  });

  after(() => {
    if (existsSync(APPLICANTS_FILE)) rmSync(APPLICANTS_FILE);
  });

  let seq = 0;

  function authHeader(access: string): { headers: { authorization: string } } {
    return { headers: { authorization: `Bearer ${access}` } };
  }

  async function registerApplicant(): Promise<{ access: string; applicantId: number }> {
    seq += 1;
    const n = String(seq).padStart(4, '0');
    const body = {
      full_name: 'Eligibility Test',
      cnic: `35202-${n}999-9`,
      email: `eligibility-test-${n}@example.com`,
      mobile: '',
      province: 'Punjab',
      gender: 'Male',
      disability: '',
      segment: 'Student',
      heard_about: 'Other',
    };
    const res = await dispatch('POST', '/api/v1/register/applicant/', { body, headers: {} });
    assert.equal(res.status, 201);
    const data = res.body as Record<string, unknown>;
    return { access: String(data['access']), applicantId: Number(data['applicant_id']) };
  }

  it('returns 401 without Authorization', async () => {
    const res = await dispatch('GET', ELIGIBILITY_PATH, { headers: {} });
    assert.equal(res.status, 401);
    assert.equal((res.body as Record<string, unknown>)['code'], 'UNAUTHORIZED');
  });

  it('returns 403 when bearer is a user token, not applicant', async () => {
    const { access } = issueTokenPair('user', 1);
    const res = await dispatch('GET', ELIGIBILITY_PATH, authHeader(access));
    assert.equal(res.status, 403);
    assert.equal((res.body as Record<string, unknown>)['code'], 'FORBIDDEN');
  });

  it('returns 404 when applicant id on token is not in store', async () => {
    const { access } = issueTokenPair('applicant', 99999);
    const res = await dispatch('GET', ELIGIBILITY_PATH, authHeader(access));
    assert.equal(res.status, 404);
    assert.equal((res.body as Record<string, unknown>)['code'], 'NOT_FOUND');
  });

  it('returns eligible true with application_status REGISTERED (fields independent)', async () => {
    const { access } = await registerApplicant();
    // eligible outcome is independent of ELIGIBLE enum on the wire for pass
    const res = await dispatch('GET', ELIGIBILITY_PATH, authHeader(access));
    assert.equal(res.status, 200);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['eligible'], true);
    assert.equal(data['application_status'], 'REGISTERED');
    assert.notEqual(data['application_status'], 'ELIGIBLE');
    assert.equal(data['reason'], null);
    assert.equal(data['notified_via'], null);
  });

  it('does not persist ELIGIBLE on disk after eligible GET', async () => {
    const { access, applicantId } = await registerApplicant();
    await dispatch('GET', ELIGIBILITY_PATH, authHeader(access));
    const record = loadApplicants().applicants.find((a) => a.applicant_id === applicantId);
    assert.ok(record);
    assert.equal(record!.application_status, 'REGISTERED');
  });

  it('returns not eligible body when record.eligible is false', async () => {
    const { access, applicantId } = await registerApplicant();
    const db = loadApplicants();
    const idx = db.applicants.findIndex((a) => a.applicant_id === applicantId);
    db.applicants[idx] = {
      ...db.applicants[idx]!,
      eligible: false,
      ineligible_reason: 'Custom verification failure.',
    };
    saveApplicants(db);

    const res = await dispatch('GET', ELIGIBILITY_PATH, authHeader(access));
    assert.equal(res.status, 200);
    const data = res.body as Record<string, unknown>;
    assert.equal(data['eligible'], false);
    assert.equal(data['application_status'], 'NOT_ELIGIBLE');
    assert.equal(data['reason'], 'Custom verification failure.');
    assert.ok(data['notified_via'] === 'EMAIL' || data['notified_via'] === 'SMS');
  });
});