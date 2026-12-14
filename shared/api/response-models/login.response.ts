import type { SessionUser } from '../../types/user/user.types';

/** POST API_URL.AUTH.LOGIN (and the shape tokenStore.setSession() takes). */
export interface LoginResponse {
  access: string;
  refresh: string;
  /** seconds */
  expires_in: number;
  user: SessionUser;
}

/** POST API_URL.AUTH.REFRESH */
export interface RefreshResponse {
  access: string;
  expires_in: number;
}
