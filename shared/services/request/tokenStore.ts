import type { SessionUser } from '../../types/user/user.types';
import type { LoginResponse } from '../../api/response-models/login.response';

/**
 * tokenStore — in-memory JWT session state. Not localStorage: the session
 * resets on reload, which is fine until the real backend decides how sessions
 * persist (httpOnly cookies are the usual answer).
 */
interface SessionState {
  accessToken: string | null;
  refreshToken: string | null;
  expiresAt: number | null;
  user: SessionUser | null;
}

const EMPTY: SessionState = { accessToken: null, refreshToken: null, expiresAt: null, user: null };
let state: SessionState = { ...EMPTY };
const listeners = new Set<() => void>();
const notify = (): void => listeners.forEach((l) => l());

/** Lets UI (e.g. the header) react to sign-in / sign-out. Returns an unsubscribe function. */
export function onSessionChange(listener: () => void): () => void {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

export function setSession({ access, refresh, expires_in, user }: LoginResponse): void {
  state = {
    accessToken: access,
    refreshToken: refresh ?? state.refreshToken,
    expiresAt: Date.now() + expires_in * 1000,
    user: user ?? state.user,
  };
  notify();
}

export function updateAccessToken(access: string, expiresIn: number): void {
  state = { ...state, accessToken: access, expiresAt: Date.now() + expiresIn * 1000 };
}

export function clearSession(): void {
  state = { ...EMPTY };
  notify();
}
export function getAccessToken(): string | null { return state.accessToken; }
export function getRefreshToken(): string | null { return state.refreshToken; }
export function getUser(): SessionUser | null { return state.user; }
export function hasSession(): boolean { return !!state.accessToken; }
export function isAccessTokenExpired(): boolean { return !state.expiresAt || Date.now() >= state.expiresAt; }
