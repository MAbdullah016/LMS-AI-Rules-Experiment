/** POST API_URL.APPLICANTS.CREATE — sent by applicantHandler.registerApplicant(). */
export interface RegisterApplicantRequest {
  name: string;
  cnic: string;
  /** Required. */
  email: string;
  /** Optional: empty string when not given. */
  mobile: string;
  province: string;
  gender: string;
  disability: string;
  segment: string;
  heard_about: string;
  /** Required on guest apply (catalog course id). */
  course_id: number;
}
