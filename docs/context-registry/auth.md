# Auth

## Rules

- **JWT:** access + refresh; registration response includes `access`, `refresh`, `expires_in`.
- **Angular:** `tokenStore` + `authInterceptor` in `shared/services/request`; refresh on expired access.
- **Applicant routes:** token identifies subject — `/api/v1/applicants/me/...` without guessable ids in URL.
- **Register** is the public apply entry that mints tokens; other apply steps require token.
- **Dev accounts** (mock API era): documented in `README.md` / `WALKTHROUGH.md` — not normative for production.
- **Password rules:** 8+ chars, letter + number (create/reset flows).

## In code

_(Filled during tasks.)_