export type NotificationChannel = 'EMAIL' | 'SMS';

export interface EligibilityResult {
  eligible: boolean;
  /** Reason shown to the applicant when not eligible. */
  reason: string | null;
  /** How the applicant was told (email/SMS). Null when eligible. */
  notified_via: NotificationChannel | null;
}
