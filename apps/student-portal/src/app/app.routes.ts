import { Routes } from '@angular/router';
import { AUTH_ROUTES, COURSE_PAGE_ROUTE } from '@lms/features';
import { applicantSessionGuard, createPasswordGuard, enrolledGuard } from './features/apply/apply.guards';
import { learnerGuard } from './features/learner/learner.guards';
import { orientationGuard } from './features/orientation/orientation.guards';

export const routes: Routes = [
  // The applicant journey comes first and needs no account; Sign in is for people who already have one.
  { path: '', pathMatch: 'full', redirectTo: 'apply/register' },

  // Sign in, forgot password, reset password (shared by every portal)
  ...AUTH_ROUTES,

  // Apply: Register -> Eligibility -> Needs assessment -> Placement -> Enrol -> Create password (then Sign in)
  {
    path: 'apply',
    loadComponent: () => import('./layouts/apply-shell/apply-shell.component').then((m) => m.ApplyShellComponent),
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'register' },
      {
        path: 'register',
        loadComponent: () => import('./features/apply/register/register.component').then((m) => m.RegisterComponent),
      },
      {
        path: 'eligibility',
        canActivate: [applicantSessionGuard],
        loadComponent: () =>
          import('./features/apply/eligibility/eligibility.component').then((m) => m.EligibilityComponent),
      },
      {
        path: 'needs-assessment',
        canActivate: [applicantSessionGuard],
        loadComponent: () =>
          import('./features/apply/needs-assessment/needs-assessment.component').then((m) => m.NeedsAssessmentComponent),
      },
      {
        path: 'placement',
        canActivate: [applicantSessionGuard],
        loadComponent: () => import('./features/apply/placement/placement.component').then((m) => m.PlacementComponent),
      },
      {
        path: 'enrol',
        canActivate: [enrolledGuard],
        loadComponent: () => import('./features/apply/enrol/enrol.component').then((m) => m.EnrolComponent),
      },
      {
        path: 'create-password',
        canActivate: [createPasswordGuard],
        loadComponent: () =>
          import('./features/apply/create-password/create-password.component').then((m) => m.CreatePasswordComponent),
      },
    ],
  },

  // Learner orientation (first login): Overview -> How to learn -> Support -> Start
  {
    path: 'orientation',
    canActivate: [orientationGuard],
    loadComponent: () =>
      import('./layouts/orientation-shell/orientation-shell.component').then((m) => m.OrientationShellComponent),
    children: [
      { path: '', pathMatch: 'full', redirectTo: 'overview' },
      {
        path: 'overview',
        loadComponent: () =>
          import('./features/orientation/overview/overview.component').then((m) => m.OrientationOverviewComponent),
      },
      {
        path: 'how-to-learn',
        loadComponent: () =>
          import('./features/orientation/how-to-learn/how-to-learn.component').then((m) => m.OrientationHowToLearnComponent),
      },
      {
        path: 'support',
        loadComponent: () =>
          import('./features/orientation/support/support.component').then((m) => m.OrientationSupportComponent),
      },
      {
        path: 'start',
        loadComponent: () =>
          import('./features/orientation/start/start.component').then((m) => m.OrientationStartComponent),
      },
    ],
  },

  // Learner: My Courses (L1 / L1b) and inside a course (L2 …)
  {
    path: 'courses',
    canActivate: [learnerGuard],
    children: [
      {
        path: '',
        pathMatch: 'full',
        loadComponent: () => import('./layouts/learner-shell/learner-shell.component').then((m) => m.LearnerShellComponent),
        children: [
          {
            path: '',
            loadComponent: () => import('./features/learner/my-courses/my-courses.component').then((m) => m.MyCoursesComponent),
          },
        ],
      },
      COURSE_PAGE_ROUTE,
    ],
  },

  { path: '**', redirectTo: 'apply/register' },
];
