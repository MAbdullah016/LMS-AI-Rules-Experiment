import type { Envelope } from '../../api/contracts/envelope.contract';
import type { PlacementResponse } from '../../api/response-models/placement.response';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

/** getPlacement — GET /api/v1/applicants/me/placement/. Available after the needs assessment is submitted. */
export async function getPlacement(): Promise<Envelope<PlacementResponse>> {
  const res = await httpClient.get(API_URL.APPLICANTS.PLACEMENT);
  return toEnvelope<PlacementResponse>(res);
}
