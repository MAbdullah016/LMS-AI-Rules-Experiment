export type UserRole = 'ADMIN' | 'INSTRUCTOR' | 'LEARNER' | 'APPLICANT';

/** The signed-in user as returned by the login endpoint. */
export interface SessionUser {
  user_id: number;
  name: string;
  role: UserRole;
  /** True until the learner has seen the orientation. Absent = treat as first login. */
  first_login?: boolean;
}
