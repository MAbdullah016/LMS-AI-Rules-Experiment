import { ApplicationConfig, provideZoneChangeDetection } from '@angular/core';
import { provideRouter, withComponentInputBinding } from '@angular/router';
import { LMS_APP_CONFIG, type LmsAppConfig } from '@lms/features';
import { routes } from './app.routes';

export const appConfig: ApplicationConfig = {
  providers: [
    provideZoneChangeDetection({ eventCoalescing: true }),
    provideRouter(routes, withComponentInputBinding()),
    {
      provide: LMS_APP_CONFIG,
      useValue: {
        portal: 'student',
        // Learners only. First sign-in -> orientation, afterwards -> My Courses.
        homeFor: (user) => (user.role === 'LEARNER' ? (user.first_login === false ? '/courses' : '/orientation/overview') : null),
      } satisfies LmsAppConfig,
    },
  ],
};
