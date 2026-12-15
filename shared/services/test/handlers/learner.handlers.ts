import type { CompleteOrientationResponse, CourseOutlineResponse, MyCoursesResponse } from '../../../api/response-models/learner.response';
import type { LearnerCourse } from '../../../types/course/course.types';
import { registerRoute, type AuthInfo, type RouteResult } from '../testRouter';
import { readJSON } from '../db';
import { logActivity } from '../activity';
import { loadUsers, saveUsers } from '../userStore';
import { COURSE_SEED, HANDOUTS_SEED, OUTLINE_RESUME_SEED, OUTLINE_SECTIONS_SEED } from '../seed/course.seed';

const FORBIDDEN: RouteResult = { status: 403, body: { code: 'FORBIDDEN', message: 'This is for learners only.' } };

/** Learner routes act on whoever the token belongs to, and only for LEARNER accounts. Returns the user id, or an error result. */
function learnerId(auth: AuthInfo | null): number | RouteResult {
  if (!auth || auth.kind !== 'user') return FORBIDDEN;
  const user = loadUsers().find((u) => u.user_id === auth.id);
  return user?.role === 'LEARNER' ? user.user_id : FORBIDDEN;
}

/** backend/learner-courses.json overrides the sample course. Edit `certificate_eligible` there to see both My Courses states. */
const loadCourses = (): LearnerCourse[] => readJSON<{ courses: LearnerCourse[] }>('learner-courses.json', { courses: [COURSE_SEED] }).courses;

// GET /api/v1/learners/courses/
registerRoute('GET', '/api/v1/learners/courses/', ({ auth }) => {
  const who = learnerId(auth);
  if (typeof who !== 'number') return who;
  const response: MyCoursesResponse = { courses: loadCourses() };
  return { status: 200, body: response };
});

// GET /api/v1/learners/courses/:course_id/outline/
registerRoute('GET', '/api/v1/learners/courses/:course_id/outline/', ({ auth, params }) => {
  const who = learnerId(auth);
  if (typeof who !== 'number') return who;

  const course = loadCourses().find((c) => c.course_id === params['course_id']);
  if (!course) return { status: 404, body: { code: 'NOT_FOUND', message: 'Course not found.' } };

  const response: CourseOutlineResponse = {
    course,
    resume: OUTLINE_RESUME_SEED,
    sections: OUTLINE_SECTIONS_SEED,
    handouts: HANDOUTS_SEED,
  };
  return { status: 200, body: response };
});

// POST /api/v1/learners/orientation/complete/ — the learner finished the first-login orientation
registerRoute('POST', '/api/v1/learners/orientation/complete/', ({ auth }) => {
  const who = learnerId(auth);
  if (typeof who !== 'number') return who;

  const users = loadUsers();
  const index = users.findIndex((u) => u.user_id === who);
  const user = users[index];
  if (user) {
    users[index] = { ...user, first_login: false };
    saveUsers(users);
    logActivity(`Orientation completed: ${user.name}`, 'success');
  }
  const response: CompleteOrientationResponse = { first_login: false };
  return { status: 200, body: response };
});
