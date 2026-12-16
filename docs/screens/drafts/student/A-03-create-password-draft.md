# A-03 — Apply Create Password (evidence draft)

> **Phase 0c** — evidence for `/run-requirements`; **not** a canonical screen spec.  
> **Contract:** [applicant-journey-contract.md](../../../product/applicant-journey-contract.md) · **Archaeology:** [A-0J-apply-journey-archaeology.md](../../../product/A-0J-apply-journey-archaeology.md)

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-03 |
| **Name** | Apply — Create Password |
| **Role** | student |
| **Type** | screen |
| **Route** | `/apply/create-password` |
| **Build order** | 3 |
| **Stepper (target)** | Step 3 of 7 ([contract](../../../product/applicant-journey-contract.md) §1) |

## Journey dependencies

| Direction | Step | Notes |
|-----------|------|--------|
| **Upstream** | **A-02** Eligibility pass | **Proposed** gate; **observed** gate is enrolment ENROLLED |
| **Downstream** | **A-04** Sign-in | Observed: `signOut()`, `flow.reset()`, `/sign-in?created=1` after success |

---

## Current UI, routes, guards, services

| Area | Evidence |
|------|----------|
| **Route** | `app.routes.ts` — `create-password`, `canActivate: [accountGuard]` |
| **Guard** | `accountGuard` — applicant role + `ApplyFlowService.enrolment()?.status === 'ENROLLED'` else redirect `/apply/placement` |
| **Component** | `create-password/create-password.component.ts`, `.html`, `.css` |
| **Services** | `createPassword()` (`applicantHandler.ts`); `signOut()` (`authHandler.ts`); `ApplyFlowService.step.set(6)` — **legacy** step index (6 of 6) |
| **Validation** | `passwordValidator`, `passwordsMatchValidator` (`@lms/validation`); `PASSWORD_HINT` |

### Observed UI behaviour

- Form: `newPassword`, `confirmPassword`; submit calls `createPassword(password)` only (no confirm in wire body — **Observed** mock validates password field only in handler).
- Success: sign out applicant session, reset flow, navigate sign-in with `created=1`.
- Errors: `ACCOUNT_EXISTS` → `accountExists` signal; field/server `formError`.
- Comment in component: last application step after enrolment (**Observed** — legacy narrative).

---

## Mock API (runtime)

| Item | Detail |
|------|--------|
| **Endpoint** | `POST /api/v1/applicants/password/` (`API_URL.AUTH.CREATE_PASSWORD`) |
| **Handler** | `shared/services/test/handlers/account.handlers.ts` |
| **Request** | `CreatePasswordRequest` — `{ password }` |
| **Response** | `CreatePasswordResponse` — `{ message }` |
| **Auth** | Applicant token; `lookupApplicant` |

### Observed handler behaviour

1. 409 `NOT_ENROLLED` if `record.enrolment?.status !== 'ENROLLED'`.
2. 422 validation via `validateCreatePassword`.
3. 409 `ACCOUNT_EXISTS` if `user_id` set or duplicate email/CNIC in `users.json`.
4. On success: append **LEARNER** user to `users.json`; set `applicant.user_id`; 201 + message.

**Gap vs ADR:** User created here with **LEARNER**, after **enrol**, not **APPLICANT** after eligibility (U-1, U-3).

---

## Django (alignment track)

| Item | Status |
|------|--------|
| **Endpoint** | `POST /api/v1/auth/create-password/` — `CreatePasswordView` (`user_authentication/views/user_authentication.py`) |
| **Body** | `token`, `password`, `confirm_password` (`CreatePasswordUseCase`) |
| **Precondition** | **Existing User** + `PASSWORD_SETUP` token — **not** apply journey path per ADR §4.5 |
| **Applicants password path** | **Not** implemented on Django |

**Proposed (ADR):** Authentication coordinates `CreateUserUseCase` + credential in one apply flow; Applicants links Applicant; single password store; apply path not token-based `PASSWORD_SETUP`.

---

## ADR-aligned target behaviour (proposed)

| Topic | Target |
|-------|--------|
| **When** | After eligibility **pass**, pre-login applicant session |
| **Outcome** | User **`APPLICANT`** + password stored; Applicants links `Applicant.user` (U-3, U-4) |
| **Idempotency** | Repeat submit must not duplicate Users (ADR §4.5) |
| **After submit** | Session handoff toward **A-04** login (exact sign-out vs keep session — **Unresolved** for spec) |
| **HTTP contract** | Path/body **TBD** in requirements; not assumed to be current mock path or Django token shape |

---

## Evidence tags summary

| Tag | Examples |
|-----|----------|
| **Observed** | ENROLLED gate; LEARNER user creation; step 6; sign-out → sign-in |
| **Proposed** | Post-eligibility; APPLICANT role; Auth-coordinated account creation |
| **Unresolved** | Target URL/request body; mock vs new handler name; post-success session |

---

## Open questions (unresolved)

- Proposed mock endpoint name: retain `/applicants/password/` with new semantics vs new route under `auth/` or `applicants/`.
- Whether UI keeps **apply shell** for create-password after stepper expands to 7 steps.
- Confirm password on wire (Django uses `confirm_password`; mock schema may differ).
- Transaction / error envelopes for partial failure (ADR requirements — spec-level).

---

## Source files

| Path | Use |
|------|-----|
| `apps/student-portal/.../create-password/*` | UI |
| `apps/student-portal/.../apply.guards.ts` | `accountGuard` |
| `shared/services/handlers/applicantHandler.ts` | `createPassword` |
| `shared/services/test/handlers/account.handlers.ts` | Mock POST |
| `shared/validation/schemas/create-password.schema.ts` | Mock validation |
| `apps/backend/user_authentication/` | Django token create-password (non-apply) |