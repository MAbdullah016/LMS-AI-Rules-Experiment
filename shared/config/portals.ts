import { CURRENT_ENV, type EnvName } from './environments/environments';

export type PortalKey = 'student' | 'admin' | 'instructor';

/** Where each portal lives. Placeholder production addresses: set the real ones when deploying. */
const PORTAL_URLS: Record<EnvName, Record<PortalKey, string>> = {
  development: { student: 'http://localhost:4200', admin: 'http://localhost:4201', instructor: 'http://localhost:4202' },
  production: {
    student: 'https://learn.lms.example.com',
    admin: 'https://admin.lms.example.com',
    instructor: 'https://teach.lms.example.com',
  },
};

export const portalUrl = (portal: PortalKey): string => PORTAL_URLS[CURRENT_ENV][portal];
