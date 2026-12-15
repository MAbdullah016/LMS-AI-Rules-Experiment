/**
 * POST API_URL.AUTH.FORGOT_PASSWORD — always the same 200 body whether or not an account exists,
 * so the endpoint cannot be used to discover who has an account.
 */
export interface ForgotPasswordResponse {
  message: string;
  /**
   * TEST API ONLY. The test API cannot send email, so it returns the path of the link it would have emailed
   * (e.g. "/reset-password?token=…"). The real backend never sends this; the UI shows it only when USE_TEST_API is on.
   */
  dev_reset_link?: string;
}
