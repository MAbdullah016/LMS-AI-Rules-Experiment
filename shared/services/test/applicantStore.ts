import type { Applicant } from '../../types/applicant/applicant.types';
import type { AssessmentAnswer } from '../../types/assessment/assessment.types';
import type { Enrolment } from '../../types/enrolment/enrolment.types';
import type { Placement } from '../../types/placement/placement.types';
import { readJSON, writeJSON } from './db';
import type { AuthInfo, RouteResult } from './testRouter';

/** applicants.json record = the Applicant entity plus what the flow adds along the way. */
export type ApplicantRecord = Applicant & {
  /** Set to false in the JSON to try the "not eligible" path. Absent = eligible. */
  eligible?: boolean;
  ineligible_reason?: string | null;
  answers?: AssessmentAnswer[];
  placement?: Placement;
  enrolment?: Enrolment;
  /** Set once the applicant has created their password (their learner account). */
  user_id?: number;
};

export interface ApplicantsDb {
  applicants: ApplicantRecord[];
}

const FILE = 'applicants.json';

/** Records saved before the field was renamed carry `status`; read them as `application_status`. */
const withApplicationStatus = (r: ApplicantRecord & { status?: ApplicantRecord['application_status'] }): ApplicantRecord => ({
  ...r,
  application_status: r.application_status ?? r.status ?? 'REGISTERED',
});

export const loadApplicants = (): ApplicantsDb => {
  const db = readJSON<ApplicantsDb>(FILE, { applicants: [] });
  return { ...db, applicants: db.applicants.map(withApplicationStatus) };
};
export const saveApplicants = (db: ApplicantsDb): void => writeJSON(FILE, db);

export type ApplicantLookup =
  | { found: true; index: number; record: ApplicantRecord }
  | { found: false; result: RouteResult };

/**
 * The applicant a request acts on is whoever the access token belongs to — never an id from the URL.
 * A token that belongs to a non-applicant (e.g. staff) is refused.
 */
export function lookupApplicant(db: ApplicantsDb, auth: AuthInfo | null): ApplicantLookup {
  if (!auth || auth.kind !== 'applicant') {
    return { found: false, result: { status: 403, body: { code: 'FORBIDDEN', message: 'This action is for applicants only.' } } };
  }
  const index = db.applicants.findIndex((a) => a.applicant_id === auth.id);
  const record = db.applicants[index];
  if (!record) {
    return { found: false, result: { status: 404, body: { code: 'NOT_FOUND', message: 'Applicant not found.' } } };
  }
  return { found: true, index, record };
}
