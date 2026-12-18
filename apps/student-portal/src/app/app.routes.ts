import { Routes } from '@angular/router';
import { accountGuard, applicantSessionGuard, enrolledGuard } from './features/apply/apply.guards';
import { orientationGuard } from './features/orientation/orientation.guards';
import { learnerSessionGuard } from './features/my-courses/learner-session.guard';

export const routes: Routes = [
  // The applicant journey comes first and needs no account; Sign in is for people who already have one.
  { path: '', pathMatch: 'full', redirectTo: 'apply/register' },

  // Sign in / forgot password
  {
    path: '',
    loadComponent: () => import('./layouts/auth-shell/auth-shell.component').then((m) => m.AuthShellComponent),
    children: [
      {
        path: 'sign-in',
        loadComponent: () => import('./features/auth/sign-in/sign-in.component').then((m) => m.SignInComponent),
      },
      {
        path: 'reset-password', // opened from the emailed link: /reset-password?token=...
        loadComponent: () =>
          import('./features/auth/reset-password/reset-password.component').then((m) => m.ResetPasswordComponent),
      },
      {
        path: 'forgot-password',
        loadComponent: () =>
          import('./features/auth/forgot-password/forgot-password.component').then((m) => m.ForgotPasswordComponent),
      },
    ],
  },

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
        canActivate: [accountGuard],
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

  {
    path: 'my-courses',
    canActivate: [learnerSessionGuard],
    loadComponent: () =>
      import('./features/my-courses/my-courses-page.component').then((m) => m.MyCoursesPageComponent),
  },

  {
    path: 'courses',
    pathMatch: 'full',
    loadComponent: () =>
      import('./features/catalog/catalog-list-page.component').then((m) => m.CatalogListPageComponent),
  },

  {
    path: 'courses/:courseId',
    loadComponent: () =>
      import('./features/catalog/catalog-detail-page.component').then(
        (m) => m.CatalogDetailPageComponent,
      ),
  },

  {
    path: 'course-entry/:courseEntryId',
    canActivate: [learnerSessionGuard],
    loadComponent: () =>
      import('./features/courses/course-entry-stub.component').then((m) => m.CourseEntryStubComponent),
  },

  { path: '**', redirectTo: 'apply/register' },
];
