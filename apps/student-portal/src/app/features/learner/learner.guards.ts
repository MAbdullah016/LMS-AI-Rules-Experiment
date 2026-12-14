import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { tokenStore } from '@lms/services';

/** My Courses and everything inside a course is for signed-in learners. */
export const learnerGuard: CanActivateFn = () =>
  tokenStore.getUser()?.role === 'LEARNER' ? true : inject(Router).parseUrl('/sign-in');
