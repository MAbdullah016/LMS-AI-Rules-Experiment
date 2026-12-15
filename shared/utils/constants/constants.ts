import type { ApplicationStatus } from '../../types/applicant/applicant.types';

export const APPLICATION_STATUS: Record<ApplicationStatus, ApplicationStatus> = {
  REGISTERED: 'REGISTERED',
  ELIGIBLE: 'ELIGIBLE',
  NOT_ELIGIBLE: 'NOT_ELIGIBLE',
  ASSESSED: 'ASSESSED',
  PLACED: 'PLACED',
  ENROLLED: 'ENROLLED',
  WAITLISTED: 'WAITLISTED',
};

/** Error codes the API returns in the envelope (`code`). */
export const ERROR_CODES = {
  VALIDATION_FAILED: 'VALIDATION_FAILED',
  DUPLICATE_CNIC: 'DUPLICATE_CNIC',
  DUPLICATE_EMAIL: 'DUPLICATE_EMAIL',
  DUPLICATE_MOBILE: 'DUPLICATE_MOBILE',
  NOT_ELIGIBLE: 'NOT_ELIGIBLE',
  ASSESSMENT_REQUIRED: 'ASSESSMENT_REQUIRED',
  INVALID_CREDENTIALS: 'INVALID_CREDENTIALS',
  INVALID_RESET_TOKEN: 'INVALID_RESET_TOKEN',
  NOT_ENROLLED: 'NOT_ENROLLED',
  ACCOUNT_EXISTS: 'ACCOUNT_EXISTS',
  UNAUTHORIZED: 'UNAUTHORIZED',
  NOT_FOUND: 'NOT_FOUND',
  NETWORK_ERROR: 'NETWORK_ERROR',
  SERVER_ERROR: 'SERVER_ERROR',
  UNKNOWN: 'UNKNOWN',
} as const;

export const ACCESS_TOKEN_SECONDS = 3600;

/** How each application status reads on screen. */
export const APPLICATION_STATUS_LABELS: Record<ApplicationStatus, string> = {
  REGISTERED: 'Registered',
  ELIGIBLE: 'Eligible',
  NOT_ELIGIBLE: 'Not eligible',
  ASSESSED: 'Assessment complete',
  PLACED: 'Placed',
  ENROLLED: 'Enrolled',
  WAITLISTED: 'Waitlisted',
};

/** Statuses that are not good news are drawn outlined instead of solid. */
export const APPLICATION_STATUS_OUTLINED: readonly ApplicationStatus[] = ['NOT_ELIGIBLE', 'WAITLISTED'];
