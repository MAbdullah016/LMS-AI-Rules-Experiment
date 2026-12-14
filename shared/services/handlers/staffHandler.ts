import type { Envelope } from '../../api/contracts/envelope.contract';
import type { CourseStudentsResponse, StaffCourseOutlineResponse } from '../../api/response-models/staff.response';
import type { CourseViewMode } from '../../types/course/course.types';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

export interface CourseViewAs {
  mode: CourseViewMode;
  /** Required when mode is 'student'. */
  studentId?: number;
}

/** getStaffCourseOutline — GET /api/v1/staff/courses/{course_id}/outline/. The Course tab as `view` would see it. */
export async function getStaffCourseOutline(courseId: string, view: CourseViewAs): Promise<Envelope<StaffCourseOutlineResponse>> {
  const params: Record<string, string | number> = { view: view.mode };
  if (view.mode === 'student' && view.studentId !== undefined) params['student_id'] = view.studentId;
  const res = await httpClient.get(API_URL.STAFF.COURSE_OUTLINE, { pathParams: { course_id: courseId }, params });
  return toEnvelope<StaffCourseOutlineResponse>(res);
}

/** getCourseStudents — GET /api/v1/staff/courses/{course_id}/students/. For the "Specific student" option. */
export async function getCourseStudents(courseId: string): Promise<Envelope<CourseStudentsResponse>> {
  const res = await httpClient.get(API_URL.STAFF.COURSE_STUDENTS, { pathParams: { course_id: courseId } });
  return toEnvelope<CourseStudentsResponse>(res);
}
