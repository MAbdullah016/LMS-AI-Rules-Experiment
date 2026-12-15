import type { AdminHome } from '../../types/admin/admin.types';
import type { CourseOutline, CourseStudent } from '../../types/course/course.types';

/** GET API_URL.ADMIN.HOME */
export type AdminHomeResponse = AdminHome;

/** GET API_URL.STAFF.COURSE_OUTLINE — the outline as seen from the requested perspective. */
export type StaffCourseOutlineResponse = CourseOutline;

/** GET API_URL.STAFF.COURSE_STUDENTS — the people a staff member can choose in "Specific student". */
export interface CourseStudentsResponse {
  students: CourseStudent[];
}
