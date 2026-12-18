import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { tokenStore } from '@lms/services';
import { learnerMayOpenMyCourses } from './learner-session.access';

/** My Courses is for signed-in learners only. Everyone else goes to sign-in. */
export const learnerSessionGuard: CanActivateFn = () => {
  const router = inject(Router);
  const user = tokenStore.getUser();
  if (!learnerMayOpenMyCourses(user?.role)) return router.parseUrl('/sign-in');
  return true;
};