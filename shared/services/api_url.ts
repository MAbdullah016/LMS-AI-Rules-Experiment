import { CURRENT_ENV, ENV } from '../config/environments/environments';

/**
 * api_url.ts — answers "WHERE does this request go?" and nothing else.
 * If the backend's base URL or a path ever changes, this is the only file to
 * edit: every handler references these entries instead of hardcoding paths.
 *
 * :id-style segments are path params, filled in by httpClient via `pathParams`.
 */
export type HttpMethod = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE';

export interface ApiEndpoint {
  method: HttpMethod;
  url: string;
}

const BASE = `${ENV[CURRENT_ENV].API_BASE_URL ?? ''}/api/v1`;

export const API_URL = {
  AUTH: {
    LOGIN: { method: 'POST', url: `${BASE}/auth/login/` },
    REFRESH: { method: 'POST', url: `${BASE}/auth/refresh/` },
    LOGOUT: { method: 'POST', url: `${BASE}/auth/logout/` },
    FORGOT_PASSWORD: { method: 'POST', url: `${BASE}/auth/forgot-password/` },
    RESET_PASSWORD: { method: 'POST', url: `${BASE}/auth/reset-password/` },
  },
  APPLICANTS: {
    CREATE: { method: 'POST', url: `${BASE}/applicants/` },
    // "me" = the applicant identified by the access token. No id in the URL, so there is nothing to guess.
    ELIGIBILITY: { method: 'GET', url: `${BASE}/applicants/me/eligibility/` },
    SUBMIT_ASSESSMENT: { method: 'POST', url: `${BASE}/applicants/me/assessment/` },
    PLACEMENT: { method: 'GET', url: `${BASE}/applicants/me/placement/` },
    ENROL: { method: 'POST', url: `${BASE}/applicants/me/enrol/` },
    // Enrolled applicant sets the password of their new account, then signs in.
    CREATE_PASSWORD: { method: 'POST', url: `${BASE}/applicants/me/password/` },
  },
  ASSESSMENT: {
    QUESTIONS: { method: 'GET', url: `${BASE}/assessment/questions/` },
  },
  LEARNERS: {
    MY_COURSES: { method: 'GET', url: `${BASE}/learners/me/courses/` },
  },
  CATALOG: {
    LIST: { method: 'GET', url: `${BASE}/catalog/courses/` },
    DETAIL: { method: 'GET', url: `${BASE}/catalog/courses/:courseId/` },
  },
} as const satisfies Record<string, Record<string, ApiEndpoint>>;
