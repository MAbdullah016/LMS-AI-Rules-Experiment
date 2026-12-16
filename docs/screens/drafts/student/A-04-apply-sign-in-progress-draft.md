# A-04 — Apply Sign-in + Progress (evidence draft)

> **Phase 0c** — evidence for `/run-requirements`; **not** a canonical screen spec.  
> **Scope:** **Apply-specific** behaviour on the **shared** Sign-in surface. Forgot/reset password and cross-portal messaging remain shared — **preserve** without re-specifying entire auth module.  
> **Contract:** [applicant-journey-contract.md](../../../product/applicant-journey-contract.md)

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-04 |
| **Name** | Apply — Sign-in + application progress resume |
| **Role** | student |
| **Type** | screen (apply overlay on shared auth) |
| **Route** | `/sign-in` (+ query `?created=1` observed after create-password) |
| **Build order** | 4 |
| **Stepper (target)** | Step 4 of 7 — user leaves apply shell for login, then re-enters apply per `next_step` |

## Journey dependencies

| Direction | Step | Notes |
|-----------|------|--------|
| **Upstream** | **A-03** Create Password | Observed arrival: `/sign-in?created=1` after password + sign-out |
| **Downstream** | **A-05** Needs Assessment | **Proposed:** after login + `GET …/me/progress/` with `next_step` e.g. `needs_assessment` |

---

## Current UI, routes, guards, services

### Shared Sign-in (preserve)

| Area | Evidence |
|------|----------|
| **Routes** | `AUTH_ROUTES` in `@lms/features` — mounted in `app.routes.ts` |
| **Component** | `shared/features/auth/sign-in/sign-in.component.ts`, `.html` |
| **Handler** | `signIn()` → `POST /api/v1/auth/login/`, `tokenStore.setSession` on success (`authHandler.ts`) |
| **Inputs** | `created` query → banner “Your password has been created…” (`sign-in.component.html`) |
| **Other auth** | `signOut`, `requestPasswordReset`, `resetPassword` — **out of scope** for apply slice except as unchanged shared behaviour |

### Student portal routing after login

| Area | Evidence |
|------|----------|
| **Config** | `apps/student-portal/src/app/app.config.ts` — `LMS_APP_CONFIG.homeFor` |
| **Observed** | Returns path only if `user.role === 'LEARNER'` (orientation vs courses via `first_login`) |
| **Observed** | `APPLICANT` (or other roles) → `null` → “This account cannot sign in here.” (`sign-in.component.ts`) |

### Progress / resume

| Area | Evidence |
|------|----------|
| **Client handler** | **None** for `GET /api/v1/applicants/me/progress/` |
| **Navigation** | No post-login redirect into `/apply/*` for applicants |

### Session storage

| Area | Evidence |
|------|----------|
| **tokenStore** | `shared/services/request/tokenStore.ts` — `SessionUser` with `role`, optional `first_login` |
| **Refresh** | `authInterceptor.ts` — on access expiry, `POST auth/refresh/` → `updateAccessToken` **only** (no user/role update) |

---

## Mock API (runtime)

### Login

| Item | Detail |
|------|--------|
| **Endpoint** | `POST /api/v1/auth/login/` |
| **Handler** | `shared/services/test/handlers/auth.handlers.ts` |
| **Auth** | Public |
| **Success body** | `LoginResponse`: `access`, `refresh`, `expires_in`, `user: { user_id, name, role, first_login? }` |
| **Users seed** | `userStore.ts` / `backend/users.json` — roles LEARNER, ADMIN, INSTRUCTOR — **no APPLICANT** users pre-seeded |
| **Observed** | Apply-created accounts are **LEARNER** at password time (legacy), so login works with `homeFor` |

### Refresh

| Item | Detail |
|------|--------|
| **Endpoint** | `POST /api/v1/auth/refresh/` |
| **Response** | `RefreshResponse`: `access`, `expires_in` only (`login.response.ts`) |
| **Observed** | Does not return `user` or `role` |

### Progress

**Missing** — no mock route (ADR U-6 proposed).

---

## Django (alignment track)

| Item | Status |
|------|--------|
| **Login** | `LoginView` — `user_id`, `name`, `role`, `is_superuser` in JSON (`user_authentication/views/user_authentication.py`) |
| **Refresh** | `RefreshView` — access + expires via `RefreshResponseSerializer`; **no** user payload in view |
| **Progress** | **Missing** on Applicants URLs |
| **first_login** | Mock login includes `first_login`; Django login snippet in view uses `is_superuser` — parity **Unresolved** for learner path |

---

## ADR-aligned target behaviour (proposed)

| Topic | Target |
|-------|--------|
| **Login** | User session after **A-03**; role **`APPLICANT`** until enrol (U-1) |
| **Shared sign-in** | Same page/flow for identifier + password; apply slice adds **resume** behaviour only |
| **Progress** | `GET /api/v1/applicants/me/progress/` — User bearer; Applicants resolves Applicant by `user_id` (U-6) |
| **Navigation** | Route to apply step per `next_step`; **must not** client-compute journey (contract §4) |
| **Session handoff** | Replace applicant session with User session (U-2) |
| **Apply shell** | Re-enter apply routes after login for steps 5–7 |

---

## Evidence tags summary

| Tag | Examples |
|-----|----------|
| **Observed** | `created=1` banner; LEARNER-only `homeFor`; refresh without role |
| **Proposed** | APPLICANT login + progress GET + dynamic apply entry |
| **Unresolved** | Where stepper shows “Login” when URL is outside `/apply`; deep-link to apply child routes |

---

## Open questions (unresolved)

- Apply entry after login: always fetch progress on success vs only when `returnUrl` / intent flag.
- Whether **A-04** documents a student-portal-only `homeFor` extension or a dedicated post-login apply router guard.
- Wire contract for `next_step` literals vs routes (`needs_assessment` vs path).
- Mock: implement progress handler + seed **APPLICANT** users at account creation (depends on **A-03** target).

### Shared auth (explicitly out of scope to change in apply slice unless required)

- Forgot/reset password flows unchanged.
- Cross-portal `ROLE_PORTAL` messaging unchanged.

---

## Source files

| Path | Use |
|------|-----|
| `shared/features/auth/sign-in/*` | Shared UI |
| `shared/services/handlers/authHandler.ts` | signIn/signOut |
| `shared/services/request/tokenStore.ts` | Session |
| `shared/services/request/authInterceptor.ts` | Refresh |
| `shared/services/test/handlers/auth.handlers.ts` | Mock login/refresh |
| `apps/student-portal/src/app/app.config.ts` | `homeFor` |
| `shared/api/response-models/login.response.ts` | Types |