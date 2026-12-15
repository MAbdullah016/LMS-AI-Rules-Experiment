import type { RegisterApplicantRequest } from '../../../api/request-models/register-applicant.request';
import type { EligibilityResponse } from '../../../api/response-models/eligibility.response';
import type { RegisterApplicantResponse } from '../../../api/response-models/register-applicant.response';
import { validateRegisterApplicant } from '../../../validation/schemas/register-applicant.schema';
import { issueTokenPair, registerRoute, type RouteResult } from '../testRouter';
import { logActivity } from '../activity';
import { ACCESS_TOKEN_SECONDS } from '../../../utils/constants/constants';
import { loadApplicants, lookupApplicant, saveApplicants, type ApplicantRecord } from '../applicantStore';

function postRegisterApplicant(body: Record<string, unknown>): RouteResult {
  const req = body as Partial<RegisterApplicantRequest>;

  const fieldErrors = validateRegisterApplicant(req);
  if (Object.keys(fieldErrors).length > 0) {
    return {
      status: 422,
      body: { code: 'VALIDATION_FAILED', message: 'Please correct the highlighted fields.', field_errors: fieldErrors },
    };
  }

  const db = loadApplicants();
  const email = String(req.email ?? '').trim().toLowerCase();
  const mobile = String(req.mobile ?? '').trim();

  if (db.applicants.some((a) => a.cnic === req.cnic)) {
    return { status: 409, body: { code: 'DUPLICATE_CNIC', message: 'An application with this CNIC already exists.' } };
  }
  if (email && db.applicants.some((a) => a.email.toLowerCase() === email)) {
    return { status: 409, body: { code: 'DUPLICATE_EMAIL', message: 'An application with this email already exists.' } };
  }
  if (mobile && db.applicants.some((a) => a.mobile === mobile)) {
    return { status: 409, body: { code: 'DUPLICATE_MOBILE', message: 'An application with this mobile number already exists.' } };
  }

  const nextId = db.applicants.length ? Math.max(...db.applicants.map((a) => a.applicant_id)) + 1 : 1;
  const record: ApplicantRecord = {
    applicant_id: nextId,
    full_name: String(req.full_name).trim(),
    cnic: String(req.cnic),
    email: String(req.email ?? '').trim(),
    mobile,
    province: String(req.province),
    gender: String(req.gender),
    disability: String(req.disability ?? ''),
    segment: String(req.segment),
    heard_about: String(req.heard_about),
    application_status: 'REGISTERED',
    created_at: new Date().toISOString(),
  };
  db.applicants.push(record);
  saveApplicants(db);
  logActivity(`New application: ${record.full_name}`, 'neutral');

  const response: RegisterApplicantResponse = {
    applicant_id: record.applicant_id,
    user_id: record.applicant_id,
    application_status: record.application_status,
    ...issueTokenPair('applicant', record.applicant_id),
    expires_in: ACCESS_TOKEN_SECONDS,
  };
  return { status: 201, body: response };
}

// Public apply registration — alias paths so handler API_URL and legacy mock clients both work.
const publicRegister = ({ body }: { body: Record<string, unknown> }) => postRegisterApplicant(body);
registerRoute('POST', '/api/v1/applicants/', publicRegister, { requireAuth: false });
registerRoute('POST', '/api/v1/register/applicant/', publicRegister, { requireAuth: false });

// GET /api/v1/applicants/eligibility/ — result of the automatic verification (token required)
registerRoute('GET', '/api/v1/applicants/eligibility/', ({ auth }) => {
  const lookup = lookupApplicant(loadApplicants(), auth);
  if (!lookup.found) return lookup.result;

  const { record } = lookup;
  const eligible = record.eligible !== false;
  const response: EligibilityResponse = {
    application_status: eligible ? record.application_status : 'NOT_ELIGIBLE',
    eligible,
    reason: eligible ? null : record.ineligible_reason ?? 'Your application did not pass verification.',
    notified_via: eligible ? null : record.email ? 'EMAIL' : 'SMS',
  };
  return { status: 200, body: response };
});
