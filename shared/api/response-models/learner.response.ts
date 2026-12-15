import type { CourseOutline, LearnerCourse } from '../../types/course/course.types';

/** GET API_URL.LEARNER.MY_COURSES */
export interface MyCoursesResponse {
  courses: LearnerCourse[];
}

/** GET API_URL.LEARNER.COURSE_OUTLINE */
export type CourseOutlineResponse = CourseOutline;

/** POST API_URL.LEARNER.COMPLETE_ORIENTATION */
export interface CompleteOrientationResponse {
  first_login: false;
}
