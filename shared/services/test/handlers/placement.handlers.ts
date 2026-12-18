import { registerRoute } from '../testRouter';
import { loadApplicants, lookupApplicant } from '../applicantStore';

// GET /api/v1/applicants/me/placement/ (token required)
registerRoute('GET', '/api/v1/applicants/me/placement/', ({ auth }) => {
  const lookup = lookupApplicant(loadApplicants(), auth);
  if (!lookup.found) return lookup.result;

  if (!lookup.record.placement) {
    return { status: 409, body: { code: 'ASSESSMENT_REQUIRED', message: 'Complete the needs assessment first.' } };
  }
  return { status: 200, body: lookup.record.placement };
});
