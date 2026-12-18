/**
 * POST API_URL.AUTH.FORGOT_PASSWORD — always the same 200 body whether or not an account exists,
 * so the endpoint cannot be used to discover who has an account.
 */
export interface ForgotPasswordResponse {
  message: string;
}
