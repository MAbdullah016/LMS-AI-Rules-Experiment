import type { LearnerCourseEnrollment } from '../../../types/course/learner-course.types';
import type { MyCoursesListResponse } from '../../../api/response-models/my-courses.response';
import { readJSON } from '../db';
import { registerRoute } from '../testRouter';

interface StoredEnrollment extends LearnerCourseEnrollment {
  user_id: number;
}

interface LearnerCoursesDb {
  enrollments: StoredEnrollment[];
}

const loadDb = (): LearnerCoursesDb =>
  readJSON<LearnerCoursesDb>('learner_courses.json', { enrollments: [] });

// GET /api/v1/learners/me/courses/ (learner access token required)
registerRoute('GET', '/api/v1/learners/me/courses/', ({ auth }) => {
  if (!auth || auth.kind !== 'user') {
    return { status: 403, body: { code: 'FORBIDDEN', message: 'Learner session required.' } };
  }

  const rows = loadDb().enrollments.filter((row) => row.user_id === auth.id);
  const enrollments: LearnerCourseEnrollment[] = rows.map(({ user_id: _userId, ...rest }) => rest);
  const body: MyCoursesListResponse = { enrollments };
  return { status: 200, body };
});