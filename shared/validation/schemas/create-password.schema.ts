import type { CreatePasswordRequest } from '../../api/request-models/create-password.request';
import { isRequired } from '../../utils/validation/validation';
import { PASSWORD_HINT, passwordIssue } from '../rules/password.rules';

/** Returns field -> message. Empty object = valid. Same function runs in the test API. */
export function validateCreatePassword(
  body: Partial<CreatePasswordRequest> | null | undefined,
): Record<string, string> {
  const password = body?.password;
  if (!isRequired(password)) return { password: 'This field is required' };
  if (passwordIssue(String(password))) return { password: PASSWORD_HINT };
  return {};
}
