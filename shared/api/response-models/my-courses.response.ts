import type { LearnerCourseEnrollment } from '../../types/course/learner-course.types';

/** GET API_URL.LEARNERS.MY_COURSES */
export type MyCoursesListResponse = {
  enrollments: LearnerCourseEnrollment[];
};