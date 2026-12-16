# A-0J — Apply journey archaeology (current implementation)

> **Status:** Evidence report for Phase 0a — **not** a specification.  
> **Authority:** Describes what is **in the repo today**. Target behaviour lives in [adr-applicant-lifecycle-user-after-eligibility.md](../architecture/adr-applicant-lifecycle-user-after-eligibility.md) and [applicant-journey-contract.md](./applicant-journey-contract.md).  
> **A-01 boundary:** Register is canonically specified in `docs/screens/student/A-01-register.md` — referenced here only for handoff and session issuance.

**Method:** Code, mock handlers, `docs/WALKTHROUGH.md` §1, and A-01 reconstruction cross-check. Tags: **Observed**, **Inferred**, **Gap** (vs accepted ADR).

---

## 1. Legacy user-visible journey (mock dev)

| # | Step (WALKTHROUGH §1) | Route | Session |
|---|------------------------|-------|---------|
| 1 | Register | `/apply/register` | None → applicant JWT after POST |
| 2 | Eligibility | `/apply/eligibility` | Applicant JWT |
| 3 | Needs assessment | `/apply/needs-assessment` | Applicant JWT |
| 4 | Placement | `/apply/placement` | Applicant JWT |
| 5 | Enrol | `/apply/enrol` | Applicant JWT |
| 6 | Create password | `/apply/create-password` | Applicant JWT (after ENROLLED) |
| 7 | Sign in | `/sign-in` | User JWT after login |

**Gap:** ADR target order is Register → Eligibility → **Create Password → Login** → Needs Assessment → Placement → Enrolment (seven apply steps + shared sign-in). Login is **not** a step in the current apply shell stepper.

---

## 2. Frontend routing and guards

**Source:** `apps/student-portal/src/app/app.routes.ts`

| Child route | `canActivate` | Notes |
|-------------|---------------|--------|
| `apply/register` | — | Public |
| `apply/eligibility` | `applicantSessionGuard` | |
| `apply/needs-assessment` | `applicantSessionGuard` | |
| `apply/placement` | `applicantSessionGuard` | |
| `apply/enrol` | `enrolledGuard` | Requires `ApplyFlowService.enrolment()` in memory |
| `apply/create-password` | `accountGuard` | Requires `enrolment().status === 'ENROLLED'` |

**Source:** `apps/student-portal/src/app/features/apply/apply.guards.ts`

- `applicantSessionGuard`: `tokenStore.getUser()?.role === 'APPLICANT'` — does **not** distinguish applicant JWT (`auth.kind === 'applicant'`) from a real User with role `APPLICANT` (none seeded in mock `users.json` today).
- `accountGuard` / `enrolledGuard`: depend on **in-memory** `ApplyFlowService` enrolment, not server enrolment alone on refresh.

**Sign-in:** `...AUTH_ROUTES` from `@lms/features` (shared across portals). Comment in `app.routes.ts` line 14: flow ends at create-password then sign-in.

**Student home routing:** `apps/student-portal/src/app/app.config.ts` — `homeFor` returns a path only for `user.role === 'LEARNER'`. Other roles get `null` → sign-in shows *This account cannot sign in here.* (**Gap** for ADR apply resume with `APPLICANT` User.)

---

## 3. Apply shell and stepper

**Source:** `shared/utils/constants/apply-steps.ts`

Six steps: Register → Eligibility → Needs assessment → Placement → Enrol → Create password. Comment: password after enrolment, then sign-in.

**Source:** `apps/student-portal/src/app/layouts/apply-shell/apply-shell.component.ts`

- Stepper reads `ApplyFlowService.step` (1-based) and `applicationStatus` for badge labels (`APPLICATION_STATUS_LABELS` in `shared/utils/constants/constants.ts`).
- Header: **Applicant** via `PortalHeaderComponent` (not learner name).

**Per-component `flow.step.set` (Observed):**

| Component | Step index set |
|-----------|----------------|
| Register | 1 (`register.component.ts`) |
| Eligibility | 2 |
| Needs assessment | 3 |
| Placement | 4 |
| Enrol | 5 |
| Create password | 6 |

**Gap:** No shell step for **Login**; target journey has seven steps including Login (contract).

---

## 4. ApplyFlowService (client state)

**Source:** `apps/student-portal/src/app/features/apply/apply-flow.service.ts`

- In-memory signals: `step`, `applicant`, `applicationStatus`, `answers`, `placement`, `enrolment`.
- Resets on `tokenStore` session clear (sign-out).
- Comment: data lives on server; service only passes state between pages; **refresh loses UI state** except where applicant token still exists — guards send user back to Register without token.

**Gap (ADR U-6):** No client call to a server **progress** resource; navigation is **component-hardcoded** (`router.navigateByUrl`) and guards use memory for enrol/create-password.

---

## 5. Screen-by-screen behaviour (UI)

### 5.1 Eligibility (A-02 precursor)

**Files:** `eligibility.component.ts`, `eligibility.component.html`

- On init: `getEligibility()` → sets `ApplyFlowService.applicationStatus` from response.
- Pass UI: copy says continue to needs assessment; button `next()` → `/apply/needs-assessment`.
- Fail UI: banner only — **no** reassessment or correction flow in UI.
- **Observed:** Client decides next route on pass without server `next_step`.

### 5.2 Needs assessment (A-05 precursor)

**Files:** `needs-assessment.component.ts`

- `getQuestions()` → `GET /api/v1/assessment/questions/` (auth required).
- Answers stored in `ApplyFlowService.answers` until submit.
- Submit: `submitAssessment(answers)` → on success navigate `/apply/placement`.
- Back from first question → `/apply/eligibility`.

### 5.3 Placement (A-06 precursor)

**Files:** `placement.component.ts`

- `getPlacement()`; confirm calls `confirmEnrolment()` then sets flow enrolment/status and navigates `/apply/enrol`.
- Enrolment is triggered from **Placement** page (not a separate “confirm” API-only step on Enrol screen).

### 5.4 Enrol (A-07 precursor)

**Files:** `enrol.component.ts`

- Displays in-memory enrolment/placement; `next()` → `/apply/create-password`.
- Does **not** call enrol API (enrol already done on Placement).

### 5.5 Create password (A-03 precursor)

**Files:** `create-password.component.ts`

- `createPassword()` → `POST /api/v1/applicants/password/`.
- Success: `signOut()`, `flow.reset()`, navigate `/sign-in?created=1`.
- Step index 6 in legacy stepper.

### 5.6 Sign-in (A-04 precursor)

**Files:** `shared/features/auth/sign-in/sign-in.component.ts` (shared)

- `signIn()` → stores full `LoginResponse` in `tokenStore` including `user.role`.
- `?created=1` shows success banner only.
- No apply progress fetch; no route to `/apply/*` after login for `APPLICANT`.

---

## 6. Client API layer (`@lms/services`)

**Source:** `shared/services/api_url.ts`, handlers under `shared/services/handlers/`

| Concern | Handler | Endpoint | Auth default |
|---------|---------|----------|----------------|
| Register | `registerApplicant` | `POST /api/v1/register/applicant/` (also alias `/api/v1/applicants/`) | `requireAuth: false` |
| Eligibility | `getEligibility` | `GET /api/v1/applicants/eligibility/` | true |
| Assessment submit | `submitAssessment` | `POST /api/v1/applicants/assessment/` | true |
| Questions | `getQuestions` | `GET /api/v1/assessment/questions/` | true |
| Placement | `getPlacement` | `GET /api/v1/applicants/placement/` | true |
| Enrol | `confirmEnrolment` | `POST /api/v1/applicants/enrol/` | true |
| Create password | `createPassword` | `POST /api/v1/applicants/password/` (`API_URL.AUTH.CREATE_PASSWORD`) | true |
| Login | `signIn` | `POST /api/v1/auth/login/` | false |

**No** `API_URL` entry or handler for `GET /api/v1/applicants/me/progress/` (**Gap**).

### 6.1 Registration session quirk

**Source:** `applicantHandler.ts` `registerApplicant`

- On success, `tokenStore.setSession` with `user: { user_id: applicant_id, role: 'APPLICANT', name }`.
- Wire response includes `user_id: applicant_id` in mock register body (`applicants.handlers.ts`) — **not** a Users table id until legacy password flow runs.

---

## 7. Mock API behaviour

**Router:** `shared/services/test/testRouter.ts` — tokens `mock.jwt.{access|refresh}.{applicant|user}.{id}.{stamp}`; parse yields `AuthInfo { kind, id }` only (no role in token).

**Applicant resolution:** `applicantStore.lookupApplicant` — requires `auth.kind === 'applicant'`; matches `applicant_id` to token id. User tokens get **403** on applicant lifecycle routes.

### 7.1 Endpoint summary

| Method | Path | Auth | Behaviour (observed) |
|--------|------|------|----------------------|
| POST | `/api/v1/register/applicant/` | Public | Creates `ApplicantRecord`, `application_status: REGISTERED`, issues **applicant** token pair |
| GET | `/api/v1/applicants/eligibility/` | Applicant | `eligible = record.eligible !== false`; does **not** persist status change to `ELIGIBLE` on pass; returns `NOT_ELIGIBLE` when `eligible === false` |
| POST | `/api/v1/applicants/assessment/` | Applicant | Validates answers; sets `placement` seed, `application_status: PLACED` |
| GET | `/api/v1/applicants/placement/` | Applicant | 409 if no placement |
| POST | `/api/v1/applicants/enrol/` | Applicant | Creates `enrolment`; updates `application_status` to ENROLLED/WAITLISTED; **does not** change `users.json` |
| POST | `/api/v1/applicants/password/` | Applicant | Requires `enrolment.status === ENROLLED`; creates **LEARNER** in `users.json`; sets `applicant.user_id` |
| POST | `/api/v1/auth/login/` | Public | Loads `users.json`; issues **user** token; returns `user.role` from file |
| POST | `/api/v1/auth/refresh/` | Public | New **access** only; no user payload |

**Test data note:** `shared/services/test/README.md` — eligibility defaults to pass; set `"eligible": false` in `applicants.json` for fail path.

**Reassessment:** No dedicated endpoint; no update-registration API for failed applicants (**Gap** for ADR U-5 policy-controlled reassessment — product rules unresolved).

---

## 8. Session and role claims (client)

**Source:** `shared/services/request/tokenStore.ts`

- `user` (`SessionUser`) set on login/register success; **unchanged** on refresh (`updateAccessToken` updates access + expiry only).
- In-memory session — cleared on full page reload.

**Source:** `shared/services/request/authInterceptor.ts`

- On expired access, calls refresh; does not re-fetch user profile or role.

**Implication for A-07 (unresolved in product spec):** If enrolment updated `users.json` role from `APPLICANT` to `LEARNER` while the client holds an session, **refresh would not update** `tokenStore.user.role`. Legacy flow creates **LEARNER** only at password time (before first login), so role promotion at enrol was never exercised.

---

## 9. Django backend (parallel track)

| Area | Observed |
|------|----------|
| `apps/backend/registration/` | Register creates **User + Applicant** together (`registration/operations/registration.py` — cited in ADR) |
| `apps/backend/applicants/` | CRUD URLs only: `applicants/`, `applicants/<id>/`, `applicants/by-user/<user_id>/` — **no** eligibility, assessment, placement, enrol, progress |
| `apps/backend/applicants/models/applicant.py` | **Required** `OneToOneField` to `User` (non-nullable) |
| `apps/backend/user_authentication/` | `LoginView`, `RefreshView`, `CreatePasswordView` at `auth/login/`, `auth/refresh/`, `auth/create-password/` |
| Login response | `user_id`, `name`, `role`, `is_superuser` — **no** `first_login` in view snippet (`user_authentication/views/user_authentication.py`) |
| Refresh response | Access + `expires_in` only (`RefreshView` + `RefreshResponseSerializer`) — **no** role/user body |
| Create password | **Existing** use case expects **PASSWORD_SETUP** token + existing User (ADR: not apply journey path) |

**Gap:** No Django HTTP implementation for apply lifecycle steps consumed by student portal today; dual-track specs must treat Django as **alignment target**, not runtime for A-02–A-07 mock-first slices unless explicitly scoped.

---

## 10. Types and status vocabulary

**Source:** `shared/types/applicant/applicant.types.ts` — `ApplicationStatus`: REGISTERED, ELIGIBLE, NOT_ELIGIBLE, ASSESSED, PLACED, ENROLLED, WAITLISTED.

**Mock vs UI:** Eligibility GET may return `application_status: REGISTERED` while `eligible: true` (does not flip persisted status to ELIGIBLE). UI badge may show **Registered** until a later step updates status (**Inferred** mismatch with WALKTHROUGH wording “Eligible”).

---

## 11. Automated test coverage

| Area | Coverage |
|------|----------|
| Register | `apps/e2e/specs/student/A01-register.spec.ts`, mock/schema unit tests (A01-tasks) |
| Eligibility → Enrol | **No** saved Playwright journey spec |
| Sign-in apply resume | **None** |
| Progress API | **N/A** (not implemented) |

---

## 12. Gaps vs accepted ADR (summary)

| ADR decision | Current implementation gap |
|--------------|------------------------------|
| U-1 Role APPLICANT until enrol | Password mock creates **LEARNER**; enrol does not change role |
| U-2 Dual auth contexts | Single applicant JWT used through enrol; no post-login User apply session |
| U-3 Password + User after eligibility | Password after **enrol**; separate from User creation timing in ADR |
| U-4 Applicant.user link at password | Mock sets `user_id` at password with LEARNER user |
| U-5 Fail eligibility | UI/API fail path exists; no reassessment API |
| U-6 Progress endpoint | **Absent** in mock and Django |
| Seven-step stepper + Login step | Six steps; login outside shell |
| Client `next_step` | Hardcoded navigations |

---

## 13. Unresolved findings for Phase 0c (per screen)

| Screen | Archaeology follow-ups for evidence drafts |
|--------|---------------------------------------------|
| **A-02** | Whether eligibility should persist `ELIGIBLE`; reassessment UX/API; fail copy vs notification claims |
| **A-03** | Target request/response for account+password; idempotency; sign-out vs session handoff |
| **A-04** | `homeFor` / post-login routing; progress handler contract; shared sign-in boundaries |
| **A-05** | User-token access to assessment routes (mock today: applicant-only `lookupApplicant`) |
| **A-06** | Confirm enrol still on Placement vs Enrol screen in target UX |
| **A-07** | Role promotion wire + **how client learns LEARNER** (login vs refresh vs enrol response vs session patch) — inspect mock/Django after any future handler changes |

**Programme policy (ADR §10.4):** Attempt limits, cooldowns, correction fields, final rejection — **not present in code**; remain open in specs.

---

## 14. References (primary paths)

| Path | Topic |
|------|--------|
| `docs/screens/student/A-01-register.md` | Frozen Register spec |
| `docs/WALKTHROUGH.md` | Legacy journey walkthrough |
| `docs/architecture/adr-applicant-lifecycle-user-after-eligibility.md` | Accepted target architecture |
| `apps/student-portal/src/app/app.routes.ts` | Apply routes |
| `shared/services/test/handlers/*.ts` | Mock apply + auth |
| `shared/services/handlers/applicantHandler.ts` | Client register + createPassword |

---

*Document path: `docs/product/A-0J-apply-journey-archaeology.md`.*