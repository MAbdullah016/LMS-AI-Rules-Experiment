import type { ApplicationStatus } from '../applicant/applicant.types';

export type NotificationChannel = 'EMAIL' | 'SMS';

export interface EligibilityResult {
  /** The application's status right now (ELIGIBLE or NOT_ELIGIBLE at this step). */
  application_status: ApplicationStatus;
  eligible: boolean;
  /** Reason shown to the applicant when not eligible. */
  reason: string | null;
  /** How the applicant was told (email/SMS). Null when eligible. */
  notified_via: NotificationChannel | null;
}
