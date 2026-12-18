import type { RegisterApplicantRequest } from '../../api/request-models/register-applicant.request';
import { isRequired, isValidEmail } from '../../utils/validation/validation';
import { isValidCnic, isValidPkMobile } from '../rules/applicant.rules';

/** Mirrors POST /api/v1/applicants/ required fields. Mobile is the only optional contact field. */
export const REGISTER_APPLICANT_REQUIRED_FIELDS = [
  'name', 'cnic', 'email', 'province', 'gender', 'segment', 'heard_about', 'course_id',
] as const;

/** Returns field -> message. Empty object = valid. Same function runs in the test API. */
export function validateRegisterApplicant(
  body: Partial<RegisterApplicantRequest> | null | undefined,
): Record<string, string> {
  const b = body ?? {};
  const errors: Record<string, string> = {};

  for (const f of REGISTER_APPLICANT_REQUIRED_FIELDS) {
    if (!isRequired(b[f])) errors[f] = 'This field is required';
  }
  if (!errors['cnic'] && !isValidCnic(String(b.cnic))) errors['cnic'] = 'Use the format 00000-0000000-0';
  if (!errors['email'] && !isValidEmail(String(b.email).trim())) errors['email'] = 'Enter a valid email address';

  const mobile = String(b.mobile ?? '').trim();
  if (mobile && !isValidPkMobile(mobile)) errors['mobile'] = 'Mobile must look like 03XX-XXXXXXX';

  const courseId = b.course_id;
  if (courseId === undefined || courseId === null) {
    if (!errors['course_id']) errors['course_id'] = 'This field is required';
  } else if (typeof courseId !== 'number' || !Number.isInteger(courseId) || courseId <= 0) {
    errors['course_id'] = 'Enter a valid course id';
  }

  return errors;
}
