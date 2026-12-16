import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { tokenStore } from '@lms/services';
import { ApplyFlowService } from './apply-flow.service';

const isApplicant = (): boolean => tokenStore.getUser()?.role === 'APPLICANT';

/** Every apply step after Register needs the applicant session that registration created. */
export const applicantSessionGuard: CanActivateFn = () =>
  isApplicant() ? true : inject(Router).parseUrl('/apply/register');

/** Target journey: Create Password after eligibility pass (A-02 / A-03). Applicant session only. */
export const createPasswordGuard: CanActivateFn = () =>
  isApplicant() ? true : inject(Router).parseUrl('/apply/register');

/** Create password is only for an applicant whose seat is confirmed (not waitlisted). */
export const accountGuard: CanActivateFn = () => {
  const router = inject(Router);
  if (!isApplicant()) return router.parseUrl('/apply/register');
  return inject(ApplyFlowService).enrolment()?.status === 'ENROLLED' ? true : router.parseUrl('/apply/placement');
};

/** The Enrol page is the result of confirming enrolment on the Placement page. */
export const enrolledGuard: CanActivateFn = () => {
  const router = inject(Router);
  if (!isApplicant()) return router.parseUrl('/apply/register');
  return inject(ApplyFlowService).enrolment() ? true : router.parseUrl('/apply/placement');
};
