import { Routes } from '@angular/router';
import { AUTH_ROUTES, COURSE_PAGE_ROUTE } from '@lms/features';
import { adminGuard, staffGuard } from './features/admin.guards';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'sign-in' },

  // Sign in, forgot password, reset password (shared by every portal)
  ...AUTH_ROUTES,

  // M1 Home
  {
    path: 'home',
    canActivate: [adminGuard],
    loadComponent: () => import('./layouts/admin-shell/admin-shell.component').then((m) => m.AdminShellComponent),
    children: [
      { path: '', loadComponent: () => import('./features/home/home.component').then((m) => m.HomeComponent) },
    ],
  },

  // Audit a course (with the view switcher): /courses/:courseId
  { path: 'courses', canActivate: [staffGuard], children: [COURSE_PAGE_ROUTE] },

  { path: '**', redirectTo: 'sign-in' },
];
