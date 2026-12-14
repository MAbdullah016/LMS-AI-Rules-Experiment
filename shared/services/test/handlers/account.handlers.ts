import type { CreatePasswordRequest } from '../../../api/request-models/create-password.request';
import type { CreatePasswordResponse } from '../../../api/response-models/create-password.response';
import { validateCreatePassword } from '../../../validation/schemas/create-password.schema';
import { registerRoute } from '../testRouter';
import { logActivity } from '../activity';
import { loadApplicants, lookupApplicant, saveApplicants } from '../applicantStore';
import { loadUsers, saveUsers } from '../userStore';

// POST /api/v1/applicants/password/ (token required)
// An ENROLLED applicant sets a password; that creates their learner account. Signing in comes next.
registerRoute('POST', '/api/v1/applicants/password/', ({ auth, body }) => {
  const db = loadApplicants();
  const lookup = lookupApplicant(db, auth);
  if (!lookup.found) return lookup.result;

  const { index, record } = lookup;
  if (record.enrolment?.status !== 'ENROLLED') {
    return { status: 409, body: { code: 'NOT_ENROLLED', message: 'Confirm your enrolment before creating a password.' } };
  }

  const fieldErrors = validateCreatePassword(body as Partial<CreatePasswordRequest>);
  if (Object.keys(fieldErrors).length > 0) {
    return { status: 422, body: { code: 'VALIDATION_FAILED', message: 'Please choose a valid password.', field_errors: fieldErrors } };
  }

  const users = loadUsers();
  const email = record.email.trim().toLowerCase();
  const exists = users.some((u) => u.cnic === record.cnic || (email !== '' && u.email.toLowerCase() === email));
  if (record.user_id !== undefined || exists) {
    return { status: 409, body: { code: 'ACCOUNT_EXISTS', message: 'An account already exists for this application. Sign in instead.' } };
  }

  const userId = Math.max(0, ...users.map((u) => u.user_id)) + 1;
  users.push({
    user_id: userId,
    name: record.full_name,
    role: 'LEARNER',
    email: record.email.trim(),
    cnic: record.cnic,
    password: String((body as Partial<CreatePasswordRequest>).password), // PLACEHOLDER: plain text in the test API
    status: 'ACTIVE',
    first_login: true,
  });
  saveUsers(users);
  db.applicants[index] = { ...record, user_id: userId };
  saveApplicants(db);
  logActivity(`Account created: ${record.full_name}`, 'success');

  const response: CreatePasswordResponse = { message: 'Your password has been created. Sign in to continue.' };
  return { status: 201, body: response };
});
