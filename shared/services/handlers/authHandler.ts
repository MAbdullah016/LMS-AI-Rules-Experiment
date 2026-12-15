import type { Envelope } from '../../api/contracts/envelope.contract';
import type { ForgotPasswordRequest } from '../../api/request-models/forgot-password.request';
import type { ResetPasswordRequest } from '../../api/request-models/reset-password.request';
import type { LoginRequest } from '../../api/request-models/login.request';
import type { ForgotPasswordResponse } from '../../api/response-models/forgot-password.response';
import type { ResetPasswordResponse } from '../../api/response-models/reset-password.response';
import type { LoginResponse } from '../../api/response-models/login.response';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';
import * as tokenStore from '../request/tokenStore';

/** signIn — on success stores the JWT pair so every later authenticated call attaches it automatically. */
export async function signIn(credentials: LoginRequest): Promise<Envelope<LoginResponse>> {
  const res = await httpClient.post(API_URL.AUTH.LOGIN, credentials, { requireAuth: false });
  const envelope = toEnvelope<LoginResponse>(res);
  if (envelope.status === 'success') tokenStore.setSession(envelope.data);
  return envelope;
}

/** signOut — clears the local session regardless of the server response. */
export async function signOut(): Promise<void> {
  await httpClient.post(API_URL.AUTH.LOGOUT, {}, { requireAuth: false });
  tokenStore.clearSession();
}

/**
 * requestPasswordReset — POST /api/v1/auth/forgot-password/. Public. Succeeds with the same message whether or not
 * the Email / CNIC matches an account; the reset link itself goes to the account's email.
 */
export async function requestPasswordReset(identifier: string): Promise<Envelope<ForgotPasswordResponse>> {
  const body: ForgotPasswordRequest = { identifier: identifier.trim() };
  const res = await httpClient.post(API_URL.AUTH.FORGOT_PASSWORD, body, { requireAuth: false });
  return toEnvelope<ForgotPasswordResponse>(res);
}

/**
 * resetPassword — POST /api/v1/auth/reset-password/. Public: the one-time `token` from the emailed link is the credential.
 * Fails with INVALID_RESET_TOKEN when the link is unknown, already used or expired.
 */
export async function resetPassword(token: string, newPassword: string): Promise<Envelope<ResetPasswordResponse>> {
  const body: ResetPasswordRequest = { token, new_password: newPassword };
  const res = await httpClient.post(API_URL.AUTH.RESET_PASSWORD, body, { requireAuth: false });
  return toEnvelope<ResetPasswordResponse>(res);
}
