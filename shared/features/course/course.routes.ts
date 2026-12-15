import type { Route } from '@angular/router';

/** `/courses/:courseId` — the course pages (tabs + outline). The same in every portal; each app adds its own guard. */
export const COURSE_PAGE_ROUTE: Route = {
  path: ':courseId',
  loadComponent: () => import('./course-shell/course-shell.component').then((m) => m.CourseShellComponent),
  children: [
    {
      path: '',
      loadComponent: () => import('./course-outline/course-outline.component').then((m) => m.CourseOutlineComponent),
    },
  ],
};
