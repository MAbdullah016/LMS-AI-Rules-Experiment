import type { UserRole } from '@lms/types';

/** Pure check for My Courses route access (R-L01-04). */
export function learnerMayOpenMyCourses(role: UserRole | undefined): boolean {
  return role === 'LEARNER';
}