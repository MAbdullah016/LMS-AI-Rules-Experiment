import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { tokenStore } from '@lms/services';
import { STAFF_ROLES } from '@lms/utils';

/** The admin home is for administrators. */
export const adminGuard: CanActivateFn = () =>
  tokenStore.getUser()?.role === 'ADMIN' ? true : inject(Router).parseUrl('/sign-in');

/** Auditing a course is for staff (administrators and instructors). */
export const staffGuard: CanActivateFn = () => {
  const role = tokenStore.getUser()?.role;
  return role && STAFF_ROLES.includes(role) ? true : inject(Router).parseUrl('/sign-in');
};
