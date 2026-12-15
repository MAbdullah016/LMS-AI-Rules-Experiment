export interface Placement {
  track: string;
  track_hours: number;
  cohort: string;
  class_code: string;
  /** ISO date, e.g. "2026-12-01" */
  start_date: string;
  duration_days: number;
  /** True when seats are full; the applicant is promoted automatically later. */
  waitlisted: boolean;
}
