import type { ApplicationStatus } from '../../types/applicant/applicant.types';

/**
 * Registration also signs the applicant in: the response carries the JWT pair, which
 * applicantHandler stores in tokenStore. Every later apply call is authenticated with it.
 */
export interface RegisterApplicantResponse {
  applicant_id: number;
  user_id: number;
  application_status: ApplicationStatus;
  access: string;
  refresh: string;
  /** seconds */
  expires_in: number;
}
