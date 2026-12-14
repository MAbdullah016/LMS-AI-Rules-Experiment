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
        portal: 'admin',
        // Administrators land on M1 Home. Every other role belongs to a different portal.
        homeFor: (user) => (user.role === 'ADMIN' ? '/home' : null),
      } satisfies LmsAppConfig,
    },
  ],
};
