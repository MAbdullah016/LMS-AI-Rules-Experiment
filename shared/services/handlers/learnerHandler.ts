import type { Envelope } from '../../api/contracts/envelope.contract';
import type {
  CompleteOrientationResponse,
  CourseOutlineResponse,
  MyCoursesResponse,
} from '../../api/response-models/learner.response';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

/** getMyCourses — GET /api/v1/learners/courses/. The signed-in learner's courses. */
export async function getMyCourses(): Promise<Envelope<MyCoursesResponse>> {
  const res = await httpClient.get(API_URL.LEARNER.MY_COURSES);
  return toEnvelope<MyCoursesResponse>(res);
}

/** getCourseOutline — GET /api/v1/learners/courses/{course_id}/outline/. The Course tab content. */
export async function getCourseOutline(courseId: string): Promise<Envelope<CourseOutlineResponse>> {
  const res = await httpClient.get(API_URL.LEARNER.COURSE_OUTLINE, { pathParams: { course_id: courseId } });
  return toEnvelope<CourseOutlineResponse>(res);
}

/** completeOrientation — POST /api/v1/learners/orientation/complete/. Ends the first-login orientation. */
export async function completeOrientation(): Promise<Envelope<CompleteOrientationResponse>> {
  const res = await httpClient.post(API_URL.LEARNER.COMPLETE_ORIENTATION, {});
  return toEnvelope<CompleteOrientationResponse>(res);
}
