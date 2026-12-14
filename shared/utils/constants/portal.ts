import type { UserRole } from '../../types/user/user.types';
import type { ApplyStepDef } from './apply-steps';

/** The one support site named in the spec (Feedback tab). */
export const SUPPORT_URL = 'https://skilling.pearsonvue.com/pearson-core/support/';

export interface PortalLink {
  id: string;
  label: string;
  href: string;
}

/** Header "?" menu. PLACEHOLDER: the spec names a Knowledge Center but gives no URL, so it points at the support site too. */
export const HELP_LINKS: readonly PortalLink[] = [
  { id: 'knowledge-center', label: 'Knowledge Center', href: SUPPORT_URL },
  { id: 'contact-support', label: 'Contact Support', href: SUPPORT_URL },
];

export const ROLE_LABELS: Record<UserRole, string> = {
  ADMIN: 'Administrator',
  INSTRUCTOR: 'Instructor',
  LEARNER: 'Learner',
  APPLICANT: 'Applicant',
};

/** Learner orientation (first login): Overview, How to learn, Support, Start. */
export const ORIENTATION_STEPS: readonly ApplyStepDef[] = [
  { title: 'Overview' },
  { title: 'How to learn' },
  { title: 'Support' },
  { title: 'Start' },
];

/** Facts shown on the orientation Overview ("30-day self-paced schedule · ~4–6 h/week"). */
export const ORIENTATION = { scheduleDays: 30, weeklyHours: '4–6' } as const;

export interface CourseTabDef {
  id: string;
  label: string;
}

/** Tabs inside a course (L2 onwards). */
export const COURSE_TABS: readonly CourseTabDef[] = [
  { id: 'course', label: 'Course' },
  { id: 'progress', label: 'Progress' },
  { id: 'dates', label: 'Dates' },
  { id: 'notes', label: 'Notes' },
  { id: 'video-library', label: 'Video Library' },
  { id: 'lab-library', label: 'Lab Library' },
];

export type PortalName = 'student' | 'admin' | 'instructor';

/** Which portal (app) each role signs in to. Sign-in itself is shared; the destination is not. */
export const ROLE_PORTAL: Record<UserRole, PortalName | null> = {
  LEARNER: 'student',
  ADMIN: 'admin',
  INSTRUCTOR: 'instructor',
  APPLICANT: null,
};

export const PORTAL_LABELS: Record<PortalName, string> = {
  student: 'Learner',
  admin: 'Skilling Administrator',
  instructor: 'Skilling Instructor',
};

/** Roles that can audit a course with the view switcher. */
export const STAFF_ROLES: readonly UserRole[] = ['ADMIN', 'INSTRUCTOR'];
