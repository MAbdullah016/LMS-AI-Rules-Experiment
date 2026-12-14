import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { tokenStore } from '@lms/services';

/** Orientation is the learner's first screen after signing in. Anyone else goes to sign-in. */
export const orientationGuard: CanActivateFn = () => {
  const router = inject(Router);
  const user = tokenStore.getUser();
  if (!user) return router.parseUrl('/sign-in');
  return user.role === 'LEARNER' ? true : router.parseUrl('/sign-in');
};
