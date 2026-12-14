/** Where an applicant is in the apply flow. */
export type ApplicationStatus =
  | 'REGISTERED'
  | 'ELIGIBLE'
  | 'NOT_ELIGIBLE'
  | 'ASSESSED'
  | 'PLACED'
  | 'ENROLLED'
  | 'WAITLISTED';

/** The Applicant entity as the API returns / stores it (snake_case, like every entity). */
export interface Applicant {
  applicant_id: number;
  full_name: string;
  cnic: string;
  email: string;
  mobile: string;
  province: string;
  gender: string;
  /** Optional on the form; empty string when not answered. */
  disability: string;
  segment: string;
  heard_about: string;
  application_status: ApplicationStatus;
  /** ISO timestamp */
  created_at: string;
}

/** Registration FORM model (camelCase, what the Register page edits). Mapped to RegisterApplicantRequest by applicantHandler. */
export interface ApplicantRegistration {
  fullName: string;
  cnic: string;
  /** Required. */
  email: string;
  /** Optional: empty string when not given. */
  mobile: string;
  province: string;
  gender: string;
  disability: string;
  segment: string;
  heardAbout: string;
}
