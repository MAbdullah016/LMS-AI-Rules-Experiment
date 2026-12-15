/** POST API_URL.AUTH.RESET_PASSWORD — `token` is the one from the emailed reset link. */
export interface ResetPasswordRequest {
  token: string;
  new_password: string;
}
