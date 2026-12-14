/** POST API_URL.AUTH.LOGIN */
export interface LoginRequest {
  /** Email or CNIC */
  identifier: string;
  password: string;
}
