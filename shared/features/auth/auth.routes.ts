import type { Routes } from '@angular/router';

/** Sign in, forgot password and reset password: the same three pages in every portal. */
export const AUTH_ROUTES: Routes = [
  {
    path: '',
    loadComponent: () => import('./auth-shell/auth-shell.component').then((m) => m.AuthShellComponent),
    children: [
      { path: 'sign-in', loadComponent: () => import('./sign-in/sign-in.component').then((m) => m.SignInComponent) },
      {
        path: 'forgot-password',
        loadComponent: () => import('./forgot-password/forgot-password.component').then((m) => m.ForgotPasswordComponent),
      },
      {
        path: 'reset-password', // opened from the emailed link: /reset-password?token=...
        loadComponent: () => import('./reset-password/reset-password.component').then((m) => m.ResetPasswordComponent),
      },
    ],
  },
];
