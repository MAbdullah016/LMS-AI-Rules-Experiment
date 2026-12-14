import type { Envelope } from '../../api/contracts/envelope.contract';
import type { AdminHomeResponse } from '../../api/response-models/staff.response';
import type { HomePeriod } from '../../types/admin/admin.types';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

/** getAdminHome — GET /api/v1/admin/home/?period=. Counts and the class schedule for the chosen window. */
export async function getAdminHome(period: HomePeriod): Promise<Envelope<AdminHomeResponse>> {
  const res = await httpClient.get(API_URL.ADMIN.HOME, { params: { period } });
  return toEnvelope<AdminHomeResponse>(res);
}
