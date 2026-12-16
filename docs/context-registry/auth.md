# Auth (Rules)

## Mock track (current Angular dev — default)

- JWT-style access/refresh stored in `tokenStore`; `authInterceptor` attaches Bearer tokens.
- Registration (`POST /api/v1/register/applicant/`) is public; subsequent apply routes require applicant session.
- Mock tokens use fake JWT segments with `applicant` kind and applicant id (`shared/services/test/testRouter.ts`).
- Mock register response includes `user_id` equal to `applicant_id` for historical client session mapping — **Django track does not copy this identity shortcut** (see DJ task file and **DJINT-0**).

## Django track (target)

- **User login:** `user_authentication` — `POST /api/v1/auth/login/` issues **user** access/refresh for `users.User`.
- **Applicant pre-login session:** separate **applicant** access (and applicant-scoped refresh when implemented) with explicit **`applicant_id`** claim and token type/purpose distinct from user tokens. Never reuse user refresh tokens for applicant sessions. Never accept applicant tokens on user-only endpoints (login, user refresh, user-scoped verify).
- **Register (Django):** Applicants view calls Authentication to issue applicant tokens after **DJA01-4**; no User created at register.
- Users CRUD: `/api/v1/users/` (staff) — see [users-architecture.md](../architecture/users-architecture.md).

## Applicant refresh (OD-3)

Implement applicant-scoped refresh in `user_authentication` if infrastructure safely supports separate rotation/revocation. If not, document limitation and required product decision in **DJA01-2** closeout — do not wire applicant sessions to `RefreshAccessTokenUseCase` without verified compatible claims.

## Portals

Shared sign-in UI; each portal sets `LMS_APP_CONFIG` for role-appropriate home routes. Cross-portal role redirects described in root `README.md`.

## Delivery

- Django auth work: [docs/tasks/backend/DJ-apply-applicants-tasks.md](../tasks/backend/DJ-apply-applicants-tasks.md) (**DJA01-2**, **DJA02-1**, **DJINT-0**).