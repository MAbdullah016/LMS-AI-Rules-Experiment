export interface Enrolment {
  enrolment_id: number;
  applicant_id: number;
  status: 'ENROLLED' | 'WAITLISTED';
  class_code: string;
  /** ISO timestamp */
  enrolled_at: string;
}
