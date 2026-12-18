import type { Envelope } from '../../api/contracts/envelope.contract';
import type { MyCoursesListResponse } from '../../api/response-models/my-courses.response';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

/** getMyCourses — GET /api/v1/learners/me/courses/. Enrollments for the signed-in learner. */
export async function getMyCourses(): Promise<Envelope<MyCoursesListResponse>> {
  const res = await httpClient.get(API_URL.LEARNERS.MY_COURSES);
  return toEnvelope<MyCoursesListResponse>(res);
}