# A-01 — Retrospective functional reconstruction (NOT an approved spec)

> **Status:** Reconstructed after the original functional specification was lost.  
> **Authority:** This document is **evidence-backed archaeology**, not product sign-off. Canonical screen specs are created later by `/run-requirements` from this draft + human review.  
> **Runtime scope for A-01:** Node mock API (`npm run mock-api`, `:3000`) + `student-portal` dev proxy. **Not** Django `apps/backend/` registration APIs.

## Evidence sources

| Source | Role in reconstruction |
|--------|-------------------------|
| `docs/tasks/student/A01-tasks.md` | Requirement IDs R-A01-01…10, QA scenarios, traceability to code, human-verify notes |
| `docs/WALKTHROUGH.md` §1 | User-facing flow, sample data, shell status labels |
| Register implementation | `apps/student-portal/…/register/*`, `apply-shell`, `app.routes.ts` |
| Mock API | `shared/services/test/handlers/applicants.handlers.ts`, `shared/validation/schemas/register-applicant.schema.ts` |
| Automated checks | `*.test.ts`, `apps/e2e/specs/student/A01-register.spec.ts` |

## Spoken checklist (Phase 0 ingest)

| Question | Answer |
|----------|--------|
| Design files | **None** |
| Live reference | **Local:** `npm run student:dev` → `http://localhost:4200/apply/register` |
| Environment URLs | **Mock :3000** + student **:4200** (not Django for this reconstruction) |
| Related docs read | `docs/WALKTHROUGH.md`, `docs/tasks/student/A01-tasks.md` |
| Replaces / extends | **Extends** already-built Register — legacy inventory from current code below |
| Other attachments | **None** |

---

## Requirement traceability (R-A01-01 … R-A01-10)

**Legend**

| Tag | Meaning |
|-----|---------|
| **Verified** | Stated in tasks (QA/traceability) and supported by tests or walkthrough |
| **Observed implementation** | Behaviour in code; not verified as a product requirement in QA / saved tests |
| **Inferred** | Deduced from implementation or copy; not quoted from a lost spec |
| **Assumption** | Reasonable product inference; needs PM/design confirmation |
| **Unresolved** | Deliberate gap or conflict |

| ID | Reconstructed requirement (short) | Tag | Evidence |
|----|-----------------------------------|-----|----------|
| **R-A01-01** | Opening **`/`** lands on **Register** (`/apply/register`). | **Verified** | QA-01; Playwright *default route…*; `app.routes.ts:9` |
| **R-A01-02** | Register renders inside **apply shell**: vertical stepper (step 1 Register), **Application status** badge (**Not submitted** before POST), applicant header (**Applicant**, not name). | **Verified** | `apply-shell.component.ts`; QA-01; WALKTHROUGH §1 |
| **R-A01-03** | Registration form fields: full name, CNIC, email, optional mobile, province, gender, optional disability, segment, heard-about; titled **Apply for the programme**. | **Verified** | `register.component.html`; WALKTHROUGH §1 row 1 |
| **R-A01-04** | Client validation on submit: mark touched, block invalid submit, show **This field is required** (and field-specific messages), focus first invalid control. | **Verified** | `register.component.ts` `err()`, `focusFirstInvalid`; QA-02; Playwright |
| **R-A01-05** | On valid submit: disable control, label **Submitting…**, POST registration, then navigate on success. | **Verified** | `submitting` signal; QA-03; Playwright |
| **R-A01-06** | Server errors map to fields (duplicate CNIC/email/mobile, validation `field_errors`) or to a form-level alert when no field mapping applies. | **Verified** | `showServerError`, handlers 409/422; QA-04, QA-08–13; API tests; saved Playwright duplicate path. *Network unreachable / unmapped 500 — see cross-cutting (QA-14/15 probes only).* |
| **R-A01-07** | Editing the form clears prior server field errors and form alert. | **Verified** | `valueChanges` subscription; QA-05 |
| **R-A01-08** | On registration success (201): set **application status** to registered, navigate to **Eligibility**; shell shows **Registered**. | **Verified** | QA-03; `ApplyFlowService`, `register.component.ts` nav. *JWT `tokenStore` — not part of this ID; see cross-cutting.* |
| **R-A01-09** | **Sign in** link on Register navigates to `/sign-in`. | **Verified** | `register.component.html`; QA-06 |
| **R-A01-10** | No draft persistence: reload without successful submit shows empty form. | **Verified** | No localStorage in register component; QA-07 |

### Cross-cutting (not separate R-A01 IDs)

| Topic | Tag | Notes |
|-------|-----|--------|
| Wildcard `**` routes redirect to `apply/register` | **Observed implementation** | `app.routes.ts:106` only — not QA / saved E2E |
| After successful registration, client persists JWT in `tokenStore` | **Observed implementation** | `applicantHandler.ts:35-42`; enables later apply routes; not asserted in QA-03 / saved E2E |
| Back button hidden on Register; `back()` navigates to sign-in | **Inferred** | `lms-back-button [isHidden]="true"`; not in QA table |
| Note “Duplicate CNIC / email is rejected automatically” | **Inferred** | UI copy only |
| `user_id` on mock response equals `applicant_id` | **Verified** | QA-08; handler L54–56 |
| Dual POST paths `/api/v1/register/applicant/` and `/api/v1/applicants/` | **Verified** | handlers L66–67; QA-11 |
| Django applicant registration | **Unresolved** | Parallel track; tasks **Human verify** flags mock-vs-Django parity |
| FormError for network abort / unmapped 500 (QA-14, QA-15) | **Inferred** | **Probe-only** feature-check; Auto **none** in tasks; **not** in saved `A01-register.spec.ts`; code path via `showServerError` / `httpClient` |

---

## Verification coverage (A01-0)

| Scenario | Role | Saved regression? |
|----------|------|-------------------|
| QA-01–07 | Browser behaviour | **Yes** — `apps/e2e/specs/student/A01-register.spec.ts` (7 tests) |
| QA-08–13 | API exams | **Yes** — `a01-register-feature-check.test.ts`, register mock/schema tests |
| QA-14 | Network abort → form alert **Cannot reach the server** | **No** — feature-check **probe only** |
| QA-15 | Unmapped 500 → form-level alert | **No** — feature-check **probe only** |

Probes are not retained as saved suite coverage per `docs/context-registry/testing.md` (injected failures dropped after feature-check).

---

## API sketch (mock scope only)

| Resource | Method | Purpose (functional) |
|----------|--------|----------------------|
| `register/applicant` | POST | Public applicant registration |
| `applicants` | POST | Legacy alias (same handler) |

**Observed implementation:** success body includes JWT fields; `registerApplicant()` writes `tokenStore` (`shared/services/handlers/applicantHandler.ts`). Mock handler issues tokens (`applicants.handlers.ts`).

**Wire model:** `RegisterApplicantRequest` / `RegisterApplicantResponse` (`shared/api/`).  
**Error codes (mock):** `VALIDATION_FAILED`, `DUPLICATE_CNIC`, `DUPLICATE_EMAIL`, `DUPLICATE_MOBILE`.

**Django:** User/applicant persistence under `apps/backend/` is documented separately (`docs/architecture/users-architecture.md`, `applicants` app). **Not** current A-01 runtime.

---

## UI states (names from delivery tasks)

`Browsing`, `ClientValidationFailed`, `AwaitingServer` (submitting), `ServerFieldErrors`, `FormError`, `Succeeded` (navigate away).

**FormError** for unreachable server / unmapped 500: layout state name from delivery; **probe-only** verification (QA-14, QA-15), not saved Playwright regression.

---

## Legacy behaviour (current built Register)

Extends existing screen; inventory from code at reconstruction time.

| # | Area | Current behaviour | Evidence |
|---|------|-------------------|----------|
| 1a | Routing (root) | `/` → `apply/register` | `app.routes.ts:9` — aligns with R-A01-01 |
| 1b | Routing (wildcard) | `**` → `apply/register` | `app.routes.ts:106` — **Observed implementation**; not R-A01-01 |
| 2 | Shell status | No POST yet → label **Not submitted** | `apply-shell.component.ts:21-24` |
| 3 | Stepper | Step 1 on load | `register.component.ts:64` |
| 4 | Required fields | fullName (min 3), cnic, email, province, gender, segment, heardAbout | `register.component.ts:49-58` |
| 5 | Optional fields | mobile, disability | template + validators |
| 6 | Submit guard | Ignores double-submit while `submitting` | `register.component.ts:88` |
| 7 | POST target | `API_URL.REGISTRATION.REGISTER_APPLICANT` | `applicantHandler.ts:33` |
| 8 | Session storage (implementation) | On success, JWT in `tokenStore`; session user from `applicant_id` | `applicantHandler.ts:35-42` — **not** R-A01-08 functional text |
| 9 | Success nav | `/apply/eligibility` | `register.component.ts:107` |
| 10 | Duplicate handling | 409 → field message on CNIC/email/mobile | `register.component.ts:120-122` |
| 11 | 422 field_errors | Mapped via `SERVER_FIELD` | `register.component.ts:17-21,116-118` |
| 12 | Sign in | `routerLink="/sign-in"` | `register.component.html:46` |
| 13 | Back | Hidden button; `back()` → `/sign-in` | template + `register.component.ts:133-135` |

---

## Open questions

Canonical requirements and scope boundaries: [docs/screens/student/A-01-register.md](../screens/student/A-01-register.md) § Open Questions.

| # | Blocking? | Item |
|---|-----------|------|
| 1 | no | Back navigation intent — **unresolved** at product level; excluded from A-01 EARS (spec documents scope only). |
| 2 | yes (release) | Django mock vs production registration parity — **unresolved**; A-01 EARS are mock-scoped; Human verify on A01-tasks. |
| 3 | no | Wildcard `**` redirect intent — **unresolved**; observed in code only (legacy row 1b). |
| 4 | — | Original EARS wording — addressed by canonical `A-01-register.md` requirements (retrospective). |

**Documented (not open):** QA-14/15 remain **probe-only** unless promoted to saved E2E; stated on canonical spec § Server and network errors.