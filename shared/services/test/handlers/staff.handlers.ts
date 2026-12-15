import type { AdminHomeResponse, CourseStudentsResponse, StaffCourseOutlineResponse } from '../../../api/response-models/staff.response';
import type { ScheduledClass } from '../../../types/admin/admin.types';
import type { OutlineResume } from '../../../types/course/course.types';
import type { UserRole } from '../../../types/user/user.types';
import { todayIso } from '../../../utils/date/date';
import { registerRoute, type AuthInfo, type RouteResult } from '../testRouter';
import { readJSON } from '../db';
import { loadApplicants } from '../applicantStore';
import { loadUsers, type UserRecord } from '../userStore';
import { isHomePeriod, periodRange } from '../periods';
import { classesSeed } from '../seed/classes.seed';
import { COURSE_CATALOG, HANDOUTS_SEED, sectionsFor, withStudentProgress, withoutProgress } from '../seed/course.seed';

const FORBIDDEN: RouteResult = { status: 403, body: { code: 'FORBIDDEN', message: 'This is for staff only.' } };
const ORGANISATION = 'Skills Share Hub (Pvt) Ltd.'; // placeholder from the mockup

/** The signed-in staff user for these routes, or an error result. */
function staffUser(auth: AuthInfo | null, roles: readonly UserRole[]): UserRecord | RouteResult {
  if (!auth || auth.kind !== 'user') return FORBIDDEN;
  const user = loadUsers().find((u) => u.user_id === auth.id);
  return user && roles.includes(user.role) ? user : FORBIDDEN;
}
const isError = (v: UserRecord | RouteResult): v is RouteResult => 'status' in v && 'body' in v;

// GET /api/v1/admin/home/?period=this_week|last_month|last_quarter (ADMIN)
registerRoute('GET', '/api/v1/admin/home/', ({ auth, body }) => {
  const who = staffUser(auth, ['ADMIN']);
  if (isError(who)) return who;

  const raw = (body['params'] as { period?: string } | undefined)?.period ?? 'this_week';
  if (!isHomePeriod(raw)) {
    return { status: 422, body: { code: 'VALIDATION_FAILED', message: 'Unknown period.', field_errors: { period: 'Use this_week, last_month or last_quarter' } } };
  }

  const today = todayIso();
  const range = periodRange(raw, today);
  const classes = readJSON<{ classes: ScheduledClass[] }>('classes.json', { classes: classesSeed(today) }).classes;
  const schedule = classes
    .filter((c) => c.starts_on >= range.from && c.starts_on <= range.to)
    .sort((a, b) => a.starts_on.localeCompare(b.starts_on));
  // New students = applications registered in the window (real data from applicants.json).
  const registered = loadApplicants().applicants.filter((a) => {
    const day = a.created_at.slice(0, 10);
    return day >= range.from && day <= range.to;
  }).length;

  const response: AdminHomeResponse = {
    organisation: ORGANISATION,
    period: raw,
    range,
    new_students_registered: registered,
    classes_scheduled: schedule.length,
    class_schedule: schedule,
  };
  return { status: 200, body: response };
});

// GET /api/v1/staff/courses/:course_id/students/ (ADMIN, INSTRUCTOR)
registerRoute('GET', '/api/v1/staff/courses/:course_id/students/', ({ auth, params }) => {
  const who = staffUser(auth, ['ADMIN', 'INSTRUCTOR']);
  if (isError(who)) return who;
  if (!COURSE_CATALOG.some((c) => c.course_id === params['course_id'])) {
    return { status: 404, body: { code: 'NOT_FOUND', message: 'Course not found.' } };
  }
  const response: CourseStudentsResponse = {
    students: loadUsers().filter((u) => u.role === 'LEARNER').map((u) => ({ student_id: u.user_id, name: u.name, email: u.email })),
  };
  return { status: 200, body: response };
});

// GET /api/v1/staff/courses/:course_id/outline/?view=staff|student|honor[&student_id=] (ADMIN, INSTRUCTOR)
registerRoute('GET', '/api/v1/staff/courses/:course_id/outline/', ({ auth, params, body }) => {
  const who = staffUser(auth, ['ADMIN', 'INSTRUCTOR']);
  if (isError(who)) return who;

  const course = COURSE_CATALOG.find((c) => c.course_id === params['course_id']);
  if (!course) return { status: 404, body: { code: 'NOT_FOUND', message: 'Course not found.' } };

  const q = (body['params'] ?? {}) as { view?: string; student_id?: string };
  const view = q.view ?? 'staff';
  if (view !== 'staff' && view !== 'student' && view !== 'honor') {
    return { status: 422, body: { code: 'VALIDATION_FAILED', message: 'Unknown view.', field_errors: { view: 'Use staff, student or honor' } } };
  }

  const base = sectionsFor(course.course_id);
  let sections = withoutProgress(base); // staff and honor: nothing completed
  let resume: OutlineResume | null = null;
  if (view === 'student') {
    const student = loadUsers().find((u) => u.user_id === Number(q.student_id) && u.role === 'LEARNER');
    if (!student) {
      return { status: 422, body: { code: 'VALIDATION_FAILED', message: 'Choose a student.', field_errors: { student_id: 'Unknown student' } } };
    }
    ({ sections, resume } = withStudentProgress(base, student.user_id));
  }

  const response: StaffCourseOutlineResponse = { course, resume, sections, handouts: HANDOUTS_SEED };
  return { status: 200, body: response };
});
