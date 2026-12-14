import type { LoginRequest } from '../../../api/request-models/login.request';
import type { ForgotPasswordResponse } from '../../../api/response-models/forgot-password.response';
import type { LoginResponse, RefreshResponse } from '../../../api/response-models/login.response';
import { ACCESS_TOKEN_SECONDS } from '../../../utils/constants/constants';
import { issueTokenPair, parseToken, registerRoute } from '../testRouter';
import { randomBytes } from 'node:crypto';
import { validateResetPassword } from '../../../validation/schemas/reset-password.schema';
import { readJSON, writeJSON } from '../db';
import { loadUsers, saveUsers } from '../userStore';
import { logActivity } from '../activity';

// POST /api/v1/auth/login/ — "Email or CNIC" + password. Reads backend/users.json (the backend team owns it).
registerRoute(
  'POST',
  '/api/v1/auth/login/',
  ({ body }) => {
    const { identifier = '', password = '' } = body as Partial<LoginRequest>;
    const users = loadUsers();
    const id = identifier.trim().toLowerCase();
    const user = users.find((u) => u.email.toLowerCase() === id || (u.cnic !== undefined && u.cnic === identifier.trim()));

    if (!user || user.password !== password) {
      return { status: 401, body: { code: 'INVALID_CREDENTIALS', message: 'Incorrect email / CNIC or password.' } };
    }
    if (user.status === 'INACTIVE') {
      return { status: 403, body: { code: 'ACCOUNT_INACTIVE', message: 'This account is inactive.' } };
    }

    const response: LoginResponse = {
      ...issueTokenPair('user', user.user_id),
      expires_in: ACCESS_TOKEN_SECONDS,
      user: { user_id: user.user_id, name: user.name, role: user.role, first_login: user.first_login ?? true },
    };
    return { status: 200, body: response };
  },
  { requireAuth: false },
);

registerRoute(
  'POST',
  '/api/v1/auth/refresh/',
  ({ body }) => {
    const who = parseToken(String(body['refresh'] ?? ''), 'refresh');
    if (!who) {
      return { status: 401, body: { code: 'INVALID_REFRESH_TOKEN', message: 'Refresh token invalid or expired. Please sign in again.' } };
    }
    const response: RefreshResponse = { access: issueTokenPair(who.kind, who.id).access, expires_in: ACCESS_TOKEN_SECONDS };
    return { status: 200, body: response };
  },
  { requireAuth: false },
);

registerRoute('POST', '/api/v1/auth/logout/', () => ({ status: 200, body: { message: 'Signed out.' } }), {
  requireAuth: false,
});

/** backend/password-resets.json — one-time reset tokens. */
interface ResetEntry {
  token: string;
  user_id: number;
  /** ISO timestamp */
  expires_at: string;
  used: boolean;
}
const RESET_TTL_MS = 60 * 60 * 1000; // 1 hour
const loadResets = (): { resets: ResetEntry[] } => readJSON<{ resets: ResetEntry[] }>('password-resets.json', { resets: [] });
const APP_URL = process.env['LMS_APP_URL'] ?? 'http://localhost:4200';

// POST /api/v1/auth/forgot-password/ — public. Same 200 whether or not the account exists (no account enumeration).
registerRoute(
  'POST',
  '/api/v1/auth/forgot-password/',
  ({ body }) => {
    const identifier = String(body['identifier'] ?? '').trim();
    if (!identifier) {
      return {
        status: 422,
        body: { code: 'VALIDATION_FAILED', message: 'Enter your email or CNIC.', field_errors: { identifier: 'This field is required' } },
      };
    }

    const key = identifier.toLowerCase();
    const user = loadUsers().find((u) => u.email.toLowerCase() === key || u.cnic === identifier);
    let devLink: string | undefined;
    if (user) {
      // A newer request replaces older links, then a one-time token is stored.
      const db = loadResets();
      db.resets.forEach((r) => { if (r.user_id === user.user_id) r.used = true; });
      const token = randomBytes(24).toString('hex');
      db.resets.push({ token, user_id: user.user_id, expires_at: new Date(Date.now() + RESET_TTL_MS).toISOString(), used: false });
      writeJSON('password-resets.json', db);
      logActivity(`Password reset requested: ${user.email}`, 'neutral');
      // The test API cannot send email, so the link is printed here (like Django's console email backend).
      devLink = `/reset-password?token=${token}`;
      console.info(`[test API] Password reset link for ${user.email}: ${APP_URL}${devLink}`);
    }

    // dev_reset_link is TEST-API-ONLY (see ForgotPasswordResponse). It also means the test API, unlike the real
    // backend, reveals whether an account exists.
    const response: ForgotPasswordResponse = {
      message: 'If an account matches, a reset link has been sent to its email address.',
      ...(devLink ? { dev_reset_link: devLink } : {}),
    };
    return { status: 200, body: response };
  },
  { requireAuth: false },
);

// POST /api/v1/auth/reset-password/ — public; the one-time token is the credential.
registerRoute(
  'POST',
  '/api/v1/auth/reset-password/',
  ({ body }) => {
    const req = body as { token?: string; new_password?: string };

    const fieldErrors = validateResetPassword(req);
    if (Object.keys(fieldErrors).length > 0) {
      return { status: 422, body: { code: 'VALIDATION_FAILED', message: 'Please choose a valid password.', field_errors: fieldErrors } };
    }

    const invalid = { status: 400, body: { code: 'INVALID_RESET_TOKEN', message: 'This reset link is invalid or has expired. Request a new one.' } };
    const db = loadResets();
    const entry = db.resets.find((r) => r.token === req.token);
    if (!entry || entry.used || Date.parse(entry.expires_at) < Date.now()) return invalid;

    const users = loadUsers();
    const index = users.findIndex((u) => u.user_id === entry.user_id);
    const user = users[index];
    if (!user) return invalid;

    // PLACEHOLDER: plaintext, like the rest of users.json in the test API. The real backend hashes passwords.
    users[index] = { ...user, password: String(req.new_password) };
    saveUsers(users);
    entry.used = true;
    writeJSON('password-resets.json', db);
    logActivity(`Password changed: ${user.email}`, 'success');

    return { status: 200, body: { message: 'Your password has been updated. You can now sign in.' } };
  },
  { requireAuth: false },
);
