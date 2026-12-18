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
