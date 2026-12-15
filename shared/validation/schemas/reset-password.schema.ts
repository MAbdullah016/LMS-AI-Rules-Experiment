import type { ResetPasswordRequest } from '../../api/request-models/reset-password.request';
import { isRequired } from '../../utils/validation/validation';
import { PASSWORD_HINT, passwordIssue } from '../rules/password.rules';

/** Returns field -> message. Empty object = valid. Same function runs in the test API. */
export function validateResetPassword(
  body: Partial<ResetPasswordRequest> | null | undefined,
): Record<string, string> {
  const b = body ?? {};
  const errors: Record<string, string> = {};
  if (!isRequired(b.token)) errors['token'] = 'This field is required';
  if (!isRequired(b.new_password)) errors['new_password'] = 'This field is required';
  else if (passwordIssue(String(b.new_password))) errors['new_password'] = PASSWORD_HINT;
  return errors;
}
