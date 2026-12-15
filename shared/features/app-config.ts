import { InjectionToken } from '@angular/core';
import type { PortalKey } from '../config/portals';
import type { SessionUser } from '../types/user/user.types';

/**
 * What differs between the portals (student / admin / instructor) while the sign-in, header and course pages are
 * shared. Each app provides this once in its app.config.ts.
 */
export interface LmsAppConfig {
  portal: PortalKey;
  /**
   * Where a signed-in user lands in THIS app, or null when this app is not for that user's role
   * (sign-in then points them to the right portal).
   */
  homeFor: (user: SessionUser) => string | null;
}

export const LMS_APP_CONFIG = new InjectionToken<LmsAppConfig>('LMS_APP_CONFIG');
