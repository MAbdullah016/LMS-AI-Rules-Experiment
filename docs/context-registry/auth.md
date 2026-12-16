# Auth (Rules)

## Mock track (current Angular dev)

- JWT-style access/refresh stored in `tokenStore`; `authInterceptor` attaches Bearer tokens.
- Registration (`register/applicant`) is public; subsequent apply routes require applicant token.
- Dev credentials: see root `README.md` (mock API / `backend/users.json` when present).

## Django track

- Login and token issuance: `user_authentication` app; custom user model `users.User`.
- Users CRUD: `/api/v1/users/` (superuser) — see `docs/architecture/users-architecture.md`.

## Portals

Shared sign-in UI; each portal sets `LMS_APP_CONFIG` for role-appropriate home routes. Cross-portal role redirects described in README.