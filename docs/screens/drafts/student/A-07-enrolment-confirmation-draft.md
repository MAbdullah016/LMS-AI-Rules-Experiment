# A-07 — Apply Enrolment Confirmation (evidence draft)

> **Phase 0c** — evidence for `/run-requirements`; **not** a canonical screen spec.  
> **Contract:** [applicant-journey-contract.md](../../../product/applicant-journey-contract.md) §9 — role promotion + client session investigation.

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-07 |
| **Name** | Apply — Enrolment Confirmation |
| **Role** | student |
| **Type** | screen |
| **Route** | `/apply/enrol` |
| **Build order** | 7 |
| **Stepper (target)** | Step 7 of 7 — apply journey terminal step before **LEARNER** surfaces |

## Journey dependencies

| Direction | Step | Notes |
|-----------|------|--------|
| **Upstream** | **A-06** Placement | **Observed:** enrol API often already called; Enrol displays result |
| **Downstream** | Learner orientation / courses | **Observed** today only after **LEARNER** login — not after Enrol screen |

---

## Current UI, routes, guards, services

| Area | Evidence |
|------|----------|
| **Route** | `enrol`, `enrolledGuard` — requires `ApplyFlowService.enrolment()` in memory |
| **Component** | `enrol/enrol.component.ts`, `.html`, `.css` |
| **Data** | Reads `flow.enrolment`, `flow.placement`, applicant name from `flow.applicant` |
| **Step** | `flow.step.set(5)` legacy |
| **Navigation** | `next()` → `/apply/create-password` (**Observed** legacy journey) |

### Observed UX

- “You are in!” style confirmation (WALKTHROUGH §1).
- **Create password** CTA — contradicts target order (password before assessment in ADR).

---

## Mock API (runtime)

| Topic | Observed |
|-------|----------|
| **Enrol POST** | Usually invoked from **A-06** Placement (`confirmEnrolment`) — see A-06 draft |
| **Enrol response** | `Enrolment` entity — `status` ENROLLED or WAITLISTED; **no** `role` field |
| **users.json** | **Not** updated on enrol |
| **Role change** | Legacy: **LEARNER** assigned at **A-03** password create (`account.handlers.ts`), before first login |

---

## Django (alignment track)

| Topic | Status |
|-------|--------|
| Enrol HTTP API | **Missing** on Applicants |
| Users role update | **Use-case pattern** per ADR — Applicants orchestrates after enrol confirmation; **not** wired to student apply flow |
| `Applicant.user` FK | Required today — ADR proposes nullable until link |

**Proposed (ADR U-1):** On successful enrolment confirmation, Applicants persists state then requests Users role **`APPLICANT` → `LEARNER`**.

---

## Role claims, login, refresh, session — investigation (no mechanism chosen)

### Client session model

| Mechanism | File | Finding |
|-----------|------|---------|
| **Login stores user** | `authHandler.ts` → `tokenStore.setSession(LoginResponse)` | `SessionUser.role` from login response body |
| **Refresh** | `authInterceptor.ts` → `updateAccessToken` | Updates **access** + expiry only; **`user.role` unchanged** |
| **JWT payload (mock)** | `testRouter.ts` `parseToken` | Only `kind` + `id`; **role not in token** |
| **Register applicant session** | `applicantHandler.ts` | Sets `role: 'APPLICANT'` with `user_id: applicant_id` — pre-User |

### Mock login response

- `auth.handlers.ts` reads `user.role` from `users.json` at login time.
- Seeded users: LEARNER, ADMIN, INSTRUCTOR — **no APPLICANT** accounts in seed.
- Target journey users (ADR): **`APPLICANT`** after account creation — **not** represented in current seed behaviour.

### Mock refresh response

- `RefreshResponse`: `{ access, expires_in }` only — **no** role or user object (`login.response.ts`).

### Django login response (observed view)

- Fields: `user_id`, `name`, `role`, `is_superuser` — **no** `first_login` in `LoginView` response_data snippet.

### Django refresh (observed view)

- `RefreshView` returns serializer data from `RefreshAccessTokenUseCase` — **access-focused**; client Angular types match mock (no user in refresh).

### Legacy journey interaction with role promotion

- Because **LEARNER** is created at password **before** login, first login already has **LEARNER** role; **enrol never changes role** in mock.
- **ADR target** inverts timing: user is **APPLICANT** through enrol screen; promotion at enrol **after** user may already be logged in with **APPLICANT** in `tokenStore.user`.

### Candidate mechanisms (document only — **not selected**)

| Option | Note |
|--------|------|
| **Re-login** | New login returns updated `user.role` from server |
| **Enrol response includes role / user** | Client calls `setSession` or patches `tokenStore.user` — **not implemented** |
| **Refresh returns user/role** | Would require API + client change — **not observed** |
| **Separate profile/whoami** | **Not present** in codebase for student apply |
| **Logout + redirect sign-in** | Forces fresh login response |

**Requirement for `/run-requirements`:** Spec must state **observed** + **target** role timing and list open mechanism decision.

---

## ADR-aligned target behaviour (proposed)

| Topic | Target |
|-------|--------|
| **Confirmation** | Applicants owns enrolment confirmed state (U-1) |
| **Role** | Users applies **`LEARNER`** via use case after confirmation |
| **UI** | Terminal apply step — **no** navigate to create-password (legacy removed) |
| **Post-apply** | Learner `homeFor` / orientation — existing student rules once role is **LEARNER** |
| **Session** | Client must reflect **LEARNER** for guards/routing — **mechanism unresolved** |

---

## Evidence tags summary

| Tag | Examples |
|-----|----------|
| **Observed** | enrolledGuard memory; next → create-password; no role update on enrol POST |
| **Proposed** | Role promotion at confirmation; APPLICANT until then |
| **Unresolved** | Role refresh mechanism; waitlist vs LEARNER; when POST runs vs Enrol-only UI |

---

## Open questions (unresolved)

- **Role refresh mechanism** after promotion (explicit product/architecture decision — see investigation table).
- Waitlisted applicants: role stays **APPLICANT**? blocked from learner surfaces?
- Whether Enrol screen triggers POST or only displays outcome from Placement.
- Atomicity if role update fails after enrol persisted (ADR §4.4).
- E2E starting point: full journey from A-01 through A-07 with new mocks.

---

## Source files

| Path | Use |
|------|-----|
| `apps/student-portal/.../enrol/*` | UI |
| `apps/student-portal/.../apply.guards.ts` | `enrolledGuard` |
| `shared/services/test/handlers/enrolment.handlers.ts` | Mock enrol |
| `shared/services/test/handlers/account.handlers.ts` | Legacy LEARNER at password |
| `shared/services/request/tokenStore.ts` | Session user role |
| `shared/services/request/authInterceptor.ts` | Refresh behaviour |
| `shared/services/test/handlers/auth.handlers.ts` | Login/refresh mock |
| `apps/backend/user_authentication/views/user_authentication.py` | Django auth views |
| `apps/student-portal/src/app/app.config.ts` | Learner routing |