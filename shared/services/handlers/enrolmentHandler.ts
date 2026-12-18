import type { Envelope } from '../../api/contracts/envelope.contract';
import type { EnrolmentResponse } from '../../api/response-models/enrolment.response';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

/** confirmEnrolment — POST /api/v1/applicants/me/enrol/. Confirms the seat (or waitlists when seats are full). Idempotent. */
export async function confirmEnrolment(): Promise<Envelope<EnrolmentResponse>> {
  const res = await httpClient.post(API_URL.APPLICANTS.ENROL, {});
  return toEnvelope<EnrolmentResponse>(res);
}
