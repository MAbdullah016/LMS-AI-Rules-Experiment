import type { Envelope } from '../../api/contracts/envelope.contract';
import type { EligibilityResponse } from '../../api/response-models/eligibility.response';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

/** getEligibility — GET /api/v1/applicants/me/eligibility/. Result of the automatic verification. */
export async function getEligibility(): Promise<Envelope<EligibilityResponse>> {
  const res = await httpClient.get(API_URL.APPLICANTS.ELIGIBILITY);
  return toEnvelope<EligibilityResponse>(res);
}
