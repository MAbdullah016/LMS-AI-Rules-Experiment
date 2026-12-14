import type { Enrolment } from '../../../types/enrolment/enrolment.types';
import { registerRoute } from '../testRouter';
import { logActivity } from '../activity';
import { loadApplicants, lookupApplicant, saveApplicants } from '../applicantStore';

// POST /api/v1/applicants/enrol/ (token required) — idempotent: a second call returns the existing enrolment
registerRoute('POST', '/api/v1/applicants/enrol/', ({ auth }) => {
  const db = loadApplicants();
  const lookup = lookupApplicant(db, auth);
  if (!lookup.found) return lookup.result;

  const { index, record } = lookup;
  if (!record.placement) {
    return { status: 409, body: { code: 'ASSESSMENT_REQUIRED', message: 'Complete the needs assessment first.' } };
  }
  if (record.enrolment) return { status: 200, body: record.enrolment };

  const lastId = Math.max(0, ...db.applicants.map((a) => a.enrolment?.enrolment_id ?? 0));
  const waitlisted = record.placement.waitlisted;
  const enrolment: Enrolment = {
    enrolment_id: lastId + 1,
    applicant_id: record.applicant_id,
    status: waitlisted ? 'WAITLISTED' : 'ENROLLED',
    class_code: record.placement.class_code,
    enrolled_at: new Date().toISOString(),
  };
  db.applicants[index] = { ...record, enrolment, application_status: enrolment.status };
  saveApplicants(db); // <-- real disk write
  logActivity(`${record.full_name} ${waitlisted ? 'waitlisted for' : 'enrolled in'} ${enrolment.class_code}`, 'success');

  return { status: 201, body: enrolment };
});
