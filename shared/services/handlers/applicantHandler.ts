import type { Envelope } from '../../api/contracts/envelope.contract';
import type { CreatePasswordRequest } from '../../api/request-models/create-password.request';
import type { RegisterApplicantRequest } from '../../api/request-models/register-applicant.request';
import type { CreatePasswordResponse } from '../../api/response-models/create-password.response';
import type { RegisterApplicantResponse } from '../../api/response-models/register-applicant.response';
import type { ApplicantRegistration } from '../../types/applicant/applicant.types';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';
import * as tokenStore from '../request/tokenStore';

/** Maps the camelCase form model to the snake_case wire model. */
export function toRegisterApplicantRequest(form: ApplicantRegistration): RegisterApplicantRequest {
  return {
    name: form.fullName.trim(),
    cnic: form.cnic,
    email: form.email,
    mobile: form.mobile,
    province: form.province,
    gender: form.gender,
    disability: form.disability,
    segment: form.segment,
    heard_about: form.heardAbout,
    course_id: form.courseId,
  };
}

/**
 * registerApplicant — POST /api/v1/applicants/. The only public apply call (an applicant has no
 * account yet). The server rejects a duplicate CNIC / email / mobile. On success the returned JWT
 * pair is stored, so eligibility / assessment / placement / enrol are all authenticated.
 */
export async function registerApplicant(form: ApplicantRegistration): Promise<Envelope<RegisterApplicantResponse>> {
  const res = await httpClient.post(API_URL.APPLICANTS.CREATE, toRegisterApplicantRequest(form), { requireAuth: false });
  const envelope = toEnvelope<RegisterApplicantResponse>(res);
  if (envelope.status === 'success') {
    const { access, refresh, expires_in, applicant_id } = envelope.data;
    tokenStore.setSession({
      access,
      refresh,
      expires_in,
      user: { user_id: applicant_id, name: form.fullName.trim(), role: 'APPLICANT' },
    });
  }
  return envelope;
}

/**
 * createPassword — POST /api/v1/applicants/me/password/. Token required. Only an ENROLLED applicant may call it; it
 * creates their learner account (Email or CNIC + this password) so they can sign in. Callable once per applicant.
 */
export async function createPassword(password: string): Promise<Envelope<CreatePasswordResponse>> {
  const body: CreatePasswordRequest = { password };
  const res = await httpClient.post(API_URL.APPLICANTS.CREATE_PASSWORD, body);
  return toEnvelope<CreatePasswordResponse>(res);
}
