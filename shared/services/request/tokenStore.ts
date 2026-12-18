import type { SessionUser } from '../../types/user/user.types';
import type { LoginResponse } from '../../api/response-models/login.response';

/**
 * tokenStore — JWT session for the SPA. Persisted in sessionStorage for the
 * tab lifetime so a route change or reload keeps the learner signed in until
 * sign-out (production will likely move this to httpOnly cookies).
 */
interface SessionState {
  accessToken: string | null;
  refreshToken: string | null;
  expiresAt: number | null;
  user: SessionUser | null;
}

const STORAGE_KEY = 'lms.session.v1';
const EMPTY: SessionState = { accessToken: null, refreshToken: null, expiresAt: null, user: null };
let state: SessionState = { ...EMPTY };
const listeners = new Set<() => void>();
const notify = (): void => listeners.forEach((l) => l());

function persist(): void {
  try {
    if (typeof sessionStorage === 'undefined') return;
    if (!state.accessToken) {
      sessionStorage.removeItem(STORAGE_KEY);
      return;
    }
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
  }
}

function hydrate(): void {
  try {
    if (typeof sessionStorage === 'undefined') return;
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return;
    const saved = JSON.parse(raw) as SessionState;
    if (!saved.accessToken || !saved.expiresAt || Date.now() >= saved.expiresAt) return;
    state = saved;
  } catch {
  }
}

hydrate();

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
  persist();
  notify();
}

export function updateAccessToken(access: string, expiresIn: number): void {
  state = { ...state, accessToken: access, expiresAt: Date.now() + expiresIn * 1000 };
  persist();
}

export function clearSession(): void {
  state = { ...EMPTY };
  persist();
  notify();
}
export function getAccessToken(): string | null { return state.accessToken; }
export function getRefreshToken(): string | null { return state.refreshToken; }
export function getUser(): SessionUser | null { return state.user; }
export function hasSession(): boolean { return !!state.accessToken; }
export function isAccessTokenExpired(): boolean { return !state.expiresAt || Date.now() >= state.expiresAt; }
