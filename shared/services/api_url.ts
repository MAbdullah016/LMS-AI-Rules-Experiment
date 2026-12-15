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
    // Enrolled applicant sets the password of their new account, then signs in.
    CREATE_PASSWORD: { method: 'POST', url: `${BASE}/applicants/password/` },
  },
  REGISTRATION: {
    REGISTER_APPLICANT: {method: 'POST', url: `${BASE}/register/applicant/`},
    },
  APPLICANTS: {
    // Apart from CREATE, these act on the applicant the access token belongs to: no id in the URL, so nothing to guess.
    ELIGIBILITY: { method: 'GET', url: `${BASE}/applicants/eligibility/` },
    SUBMIT_ASSESSMENT: { method: 'POST', url: `${BASE}/applicants/assessment/` },
    PLACEMENT: { method: 'GET', url: `${BASE}/applicants/placement/` },
    ENROL: { method: 'POST', url: `${BASE}/applicants/enrol/` },
  },
  ASSESSMENT: {
    QUESTIONS: { method: 'GET', url: `${BASE}/assessment/questions/` },
  },
  LEARNER: {
    MY_COURSES: { method: 'GET', url: `${BASE}/learners/courses/` },
    COURSE_OUTLINE: { method: 'GET', url: `${BASE}/learners/courses/:course_id/outline/` },
    // Called when the learner finishes the first-login orientation, so it is not shown again.
    COMPLETE_ORIENTATION: { method: 'POST', url: `${BASE}/learners/orientation/complete/` },
  },
  // Staff only (ADMIN / INSTRUCTOR)
  ADMIN: {
    HOME: { method: 'GET', url: `${BASE}/admin/home/` },
  },
  STAFF: {
    // ?view=staff|student|honor (and &student_id= for `student`)
    COURSE_OUTLINE: { method: 'GET', url: `${BASE}/staff/courses/:course_id/outline/` },
    COURSE_STUDENTS: { method: 'GET', url: `${BASE}/staff/courses/:course_id/students/` },
  },
} as const satisfies Record<string, Record<string, ApiEndpoint>>;
