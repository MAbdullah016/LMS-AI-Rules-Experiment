# A-01 — Apply Register

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-01 |
| **Name** | Apply — Register |
| **Role** | student |
| **App / package** | `student-portal` (tentative) |
| **Type** | screen |
| **Route** | `/apply/register` |
| **Status** | design |
| **Sources** | Retrospective reconstruction — [A-01-functional-reconstruction.md](../../product/A-01-functional-reconstruction.md); not an original approved functional spec |

## Context

Phase 0 spoken checklist (recorded answers):

| Question | Answer |
|----------|--------|
| Design files | None |
| Live reference | Local `npm run student:dev` → `http://localhost:4200/apply/register` |
| Environment URLs | Mock API `:3000`; student portal `:4200` (A-01 runtime scope) |
| Related docs | `docs/WALKTHROUGH.md`, `docs/tasks/student/A01-tasks.md` (delivery traceability) |
| Replaces / extends | Extends built Register screen |
| Other attachments | None |

Registration behaviour on this screen is scoped to the **mock-first** public applicant registration API (`docs/product/constraints.md`). Django backend registration is out of scope for these requirements.

## Legacy behaviour

| # | Area | Legacy does | Evidence |
|---|------|-------------|----------|
| 1a | Routing (root) | `/` redirects to `apply/register` | `apps/student-portal/src/app/app.routes.ts:9` |
| 1b | Routing (wildcard) | `**` redirects to `apply/register` | `apps/student-portal/src/app/app.routes.ts:106` |
| 2 | Shell status | Before successful registration, badge shows **Not submitted** | `apps/student-portal/src/app/layouts/apply-shell/apply-shell.component.ts:21-24` |
| 3 | Stepper | Register is step 1 on load | `apps/student-portal/src/app/features/apply/register/register.component.ts:64` |
| 4 | Required fields | fullName (min 3), cnic, email, province, gender, segment, heardAbout | `register.component.ts:49-58` |
| 5 | Optional fields | mobile, disability | `register.component.html`; `register.component.ts:53-57` |
| 6 | Submit guard | Ignores another submit while request in flight | `register.component.ts:88` |
| 7 | POST | Public registration POST via registration handler URL | `shared/services/handlers/applicantHandler.ts:33` |
| 8 | Session storage | On success, client stores JWT access/refresh in session store | `applicantHandler.ts:35-42` |
| 9 | Success navigation | Navigates to `/apply/eligibility` | `register.component.ts:107` |
| 10 | Duplicate errors | 409 duplicate codes map to CNIC, email, or mobile field messages | `register.component.ts:120-122` |
| 11 | Validation errors | 422 `field_errors` map to form controls | `register.component.ts:17-21,116-118` |
| 12 | Sign in link | Link to `/sign-in` | `register.component.html:46` |
| 13 | Back control | Back button hidden; programmatic back goes to sign-in | `register.component.html:35`; `register.component.ts:133-135` |

Covered: 1a→R-A01-01; 2→R-A01-02 (before successful registration); 3→R-A01-02; 4→R-A01-03,R-A01-04; 5→R-A01-03; 6→R-A01-05; 7→R-A01-05; 9→R-A01-08; 10→R-A01-06; 11→R-A01-06; 12→R-A01-09.

R-A01-04, R-A01-07, R-A01-08 (**Registered** status after success), and R-A01-10 have no single legacy row; covered via QA/traceability in reconstruction and saved tests.

Out of scope: 1b, 8, 13.

## States

| # | State | Entered when | Leaves to | Who or what triggers it |
|---|-------|----------------|-----------|-------------------------|
| 1 | Browsing | Register visible with empty or partial form | ClientValidationFailed, AwaitingServer, Sign in, or page reload | User opens Register |
| 2 | ClientValidationFailed | User submits while required or client-invalid fields | Browsing (user edits) | Submit with invalid form |
| 3 | AwaitingServer | Valid submit; registration request in flight | Succeeded, ServerFieldErrors, or FormError | User submits valid form |
| 4 | ServerFieldErrors | Server returns field-mapped duplicate or validation error | Browsing (user edits; errors clear per R-A01-07) | Registration error response |
| 5 | FormError | Registration error with no field mapping, or network failure | Browsing (user edits; alert clears per R-A01-07) | Registration or network failure |
| 6 | Succeeded | Registration HTTP success | None on this screen (navigation to Eligibility) | Successful registration response |

**Succeeded** is the terminal state name on this screen. On success, **Application status** changes from **Not submitted** to **Registered** (R-A01-08); observed on Eligibility in QA-03. **FormError** for network / unmapped server errors (rows 5) is probe-verified only (QA-14, QA-15; not saved Playwright). Reload without success returns to Browsing with empty fields (R-A01-10).

## Summary

A public visitor lands on the first apply step, fills a single-page registration form inside the apply shell, and either corrects client-side problems, waits through submit, sees server-mapped or form-level errors, or completes registration and continues to Eligibility with status **Registered**. Option lists and wire models are supplied by shared packages; the shell shows step **Register**, badge **Not submitted** until success, and header **Applicant**. This screen does not load eligibility, assessment, or placement data, does not decide Django-vs-mock runtime, and does not define wildcard routing or exposed back navigation (legacy only). Mock-first `POST` registration is the only HTTP mutation; JWT persistence on success is handler behaviour outside R-A01-08 text.

**Order:** Build #1 in [docs/screens/INDEX.md](../INDEX.md); delivery [docs/tasks/student/A01-tasks.md](../../tasks/student/A01-tasks.md).

## Layout

Apply shell: portal header, sidebar (**Application status** badge, stepper on **Register**), main column = registration form and actions. Responsive: form fields in a two-column grid on wide viewports; stack on narrow (design-owned).

### Browsing — R-A01-01, R-A01-02, R-A01-03, R-A01-09, R-A01-10

```
┌ Header: Applicant · programme title ─────────────────────────────┐
│ Side: [Not submitted]  Stepper: ● Register ─ …                   │
├──────────────────────────────────────────────────────────────────┤
│ Apply for the programme                                          │
│ [ Full name ] [ CNIC ] [ Email ] [ Mobile (optional) ]             │
│ [ Province ] [ Gender ] [ Disability opt ] [ Segment ] [ Heard ] │
│                              [ Submit application ]              │
│ Already have an account? Sign in                                 │
└──────────────────────────────────────────────────────────────────┘
```

### ClientValidationFailed — R-A01-04

Same shell as Browsing; one or more fields show client messages; first invalid field has focus.

```
│ Full name ──► This field is required   (focus here)              │
│ CNIC ──► …                                                       │
│                              [ Submit application ]              │
```

### AwaitingServer — R-A01-05

Same shell; submit control disabled, label **Submitting…**; field values unchanged.

### ServerFieldErrors — R-A01-06, R-A01-07

Same shell; duplicate or validation messages on matching fields (no form-level alert when a field is mapped).

```
│ CNIC ──► An application with this CNIC already exists.           │
```

### FormError — R-A01-06, R-A01-07

Same shell; form-level alert (role **alert**) when no field mapping or network unreachable.

```
│ ⚠ Cannot reach the server                                        │
│                              [ Submit application ]              │
```

### Succeeded — R-A01-08

Terminal on this route: handler success updates flow status to **Registered** then navigation to Eligibility (user may not linger on Register).

Focus after invalid submit: first field with `aria-invalid` (R-A01-04).

## Code shape

Legend: **◇** exists, this gate calls and does not change it.

```
┌ package @lms/types ──────────────────────────────────────────────┐
│ ┌ ApplicantRegistration ◇ ─────────────────────────────────────┐ │
│ │ fullName · cnic · email · mobile · province · gender ·       │ │
│ │ disability · segment · heardAbout                            │ │
│ └──────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
              │
              ▼
┌ package @lms/api ────────────────────────────────────────────────┐
│ ┌ RegisterApplicantRequest ◇ · RegisterApplicantResponse ◇       │
│ ┌ Envelope / ErrorEnvelope ◇                                   │
│ └──────────────────────────────────────────────────────────────┘ │
└──────────────────────────────┬───────────────────────────────────┘
              │ toRegisterApplicantRequest · registerApplicant
              ▼
┌ package @lms/services (handlers) ─────────────────────────────────┐
│ ┌ applicantHandler ◇ ──────────────────────────────────────────┐ │
│ │ toRegisterApplicantRequest(form)                             │ │
│ │ registerApplicant(form) → Envelope<RegisterApplicantResponse>│ │
│ └──────────────────────────────────────────────────────────────┘ │
└──────────────────────────────┬───────────────────────────────────┘
              │ httpClient.post (requireAuth: false)
              ▼
┌ package @lms/validation ─────────────────────────────────────────┐
│ cnicValidator · emailValidator · pkMobileValidator ◇             │
│ validateRegisterApplicant (mock server) ◇                      │
└──────────────────────────────────────────────────────────────────┘

┌ package @lms/utils ──────────────────────────────────────────────┐
│ PROVINCES · GENDERS · DISABILITY · SEGMENTS · HEARD_ABOUT ◇      │
│ fieldErrorsOf · ERROR_CODES ◇                                    │
└──────────────────────────────────────────────────────────────────┘

┌ package student-portal ────────────────────────────────────────────┐
│ ┌ apply shell + Register surface ◇ ────────────────────────────┐ │
│ │ reads option constants · binds ApplicantRegistration form    │ │
│ │ calls registerApplicant · updates ApplyFlowService signals   │ │
│ │ routes: `/` → register · child `apply/register`              │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ApplyFlowService ◇ — step, applicationStatus (success)           │
└──────────────────────────────────────────────────────────────────┘
```

**What this locks:** `ApplicantRegistration` → `RegisterApplicantRequest` mapping; `registerApplicant` as the only registration call from Register; apply-shell status badge driven by `ApplyFlowService.applicationStatus` (null → **Not submitted** label); mock `POST` registration paths.

**What stays free:** private helpers on the Register surface, exact CSS grid breakpoints, hidden back control wiring, session token storage details.

Verify: `apps/e2e/specs/student/A01-register.spec.ts`, `shared/validation/schemas/register-applicant.schema.test.ts`, `shared/services/test/applicants-register.test.ts`, `shared/services/test/a01-register-feature-check.test.ts`

Not called from this surface: eligibility GET, assessment POST, placement GET, enrol POST, `createPassword`, authenticated applicant routes except via post-success navigation away.

## Requirements

### Entry and apply shell

The visitor reaches Register from the application entry URL and sees the apply flow shell with step 1 and status before submit.

- **R-A01-01** — WHEN the user opens `/`, the system SHALL show Register at `/apply/register`.
- **R-A01-02** — WHILE Register is shown before successful registration, the system SHALL show the apply shell with step **Register**, **Application status** **Not submitted**, and header label **Applicant** (not the user's name).

Example: open `/` → URL `/apply/register`, sidebar shows **Not submitted**, stepper on Register.

### Registration form

The user completes the programme application identity and interest fields on one page.

- **R-A01-03** — WHILE Register is shown, the system SHALL show title **Apply for the programme** and fields **Full name**, **CNIC**, **Email**, optional **Mobile (optional)**, **Province / territory**, **Gender**, optional **Person with disability (optional)**, **Applicant segment**, and **How did you hear about us?**.

### Client validation

Invalid submit is blocked with visible messages and focus on the first problem field.

- **R-A01-04** — WHEN the user activates **Submit application** while a required field is empty or client-invalid, the system SHALL NOT send a registration request, SHALL show **This field is required** on empty required fields or the field-specific message (**Enter your full name as on your CNIC**, **Use the format 00000-0000000-0**, **Enter a valid email address**, **Mobile must look like 03XX-XXXXXXX** where applicable), and SHALL focus the first invalid field.

Example: submit with all required fields empty → **This field is required** on **Full name**, focus on **Full name**.

### Submit and in-flight

Valid submit shows a busy state and one registration request to the mock-first public applicant registration endpoint.

- **R-A01-05** — WHEN the user activates **Submit application** with a valid form, the system SHALL disable **Submit application**, show label **Submitting…**, and SHALL send one public applicant registration request. WHILE a registration request is in flight, activating **Submit application** again SHALL NOT send another registration request.

### Server and network errors

Duplicate and validation errors appear on fields; other failures appear as a form-level alert. Editing clears stale server messages.

**Verification:** Saved regression covers duplicate and server field-validation paths (QA-04, QA-08–13; saved Playwright). Network unreachable and unmapped-500 form alerts are **probe-only** (QA-14, QA-15; not in `A01-register.spec.ts`).

- **R-A01-06** — WHEN the registration request fails with duplicate CNIC, duplicate email, duplicate mobile, or server field validation errors, the system SHALL show the server message on the matching field, or a form-level alert when no field mapping applies. WHEN the registration request fails because the client cannot reach the server, the system SHALL show a form-level alert with **Cannot reach the server**. WHEN the registration request fails with an unmapped server error body, the system SHALL show a form-level alert with the server error message.

Example: duplicate CNIC → message on **CNIC**; user remains on Register.

Verification: feature-check probe only (QA-14, QA-15); network and unmapped-500 alerts not saved Playwright regression.

Example: network abort during submit → form-level alert **Cannot reach the server**.

Example: HTTP 500 with message text → form-level alert shows that message.

- **R-A01-07** — WHEN the user edits any form field after server field errors or a form-level alert are shown, the system SHALL clear all server field errors and the form-level alert.

### Success

Successful registration continues the apply flow with updated status.

- **R-A01-08** — WHEN registration succeeds, the system SHALL set **Application status** to **Registered** (replacing **Not submitted**), and SHALL navigate to Eligibility.

Example: after 201 → URL `/apply/eligibility`, **Application status** shows **Registered**. While Register is still shown before success, status remains **Not submitted** (R-A01-02).

### Sign in and form persistence

- **R-A01-09** — WHEN the user activates **Sign in**, the system SHALL navigate to Sign in.

QA-06 and saved Playwright verify **Sign in** from **Browsing** only. In the current build, the **Sign in** link stays active while a registration request is in flight (**AwaitingServer**); that is **observed implementation**, not an additional verified requirement.

- **R-A01-10** — WHEN the user reloads Register without a successful registration on that visit, the system SHALL show empty registration fields.

Example: partially filled form, reload before submit → all fields empty.

## Open Questions

### Deferred or excluded from this spec (not product sign-off)

- Whether production registration SHALL use the Django backend instead of the mock API for this flow.
  Recommended: Keep A-01 EARS mock-scoped; parity remains release / Human verify (A01-tasks).
  **Answered (A-01 spec scope only):** These requirements apply to mock-first registration only. Django parity criteria are **not** resolved in this document.

- Whether unknown URLs (`**` wildcard) must always redirect to Register.
  Recommended: Do not state in EARS until PM defines global fallback policy.
  **Answered (A-01 spec scope only):** Wildcard redirect is **not** required by R-A01-01; legacy row 1b observed only. **Product intent: unresolved.**

- Whether hidden back navigation to Sign in is intended product behaviour.
  Recommended: No EARS while the back control stays hidden.
  **Answered (A-01 spec scope only):** No R-A01 requirement for back; legacy row 13 out of scope. **Product intent: unresolved.**

### Unresolved product decisions (outside this specification)

| Topic | Status |
|-------|--------|
| Django mock vs production registration parity | Unresolved — A01-tasks Human verify |
| Global `**` fallback to Register | Unresolved |
| Back navigation intent (if control exposed) | Unresolved |

## Navigation

| Direction | Target | Trigger | Requirements |
|-----------|--------|---------|--------------|
| In | `/apply/register` | User opens `/` (redirect) or navigates to apply register route | R-A01-01 |
| In | `/apply/register` | Direct URL or apply default child redirect | R-A01-02 |
| Out | `/apply/eligibility` | Successful registration response | R-A01-08 |
| Out | `/sign-in` | User activates **Sign in** | R-A01-09 |
| Out | (same route, empty form) | Full page reload without success on visit | R-A01-10 |

Guards on later apply steps are not entered from Register until success navigates forward. Wildcard `**` → Register is not a navigation requirement (legacy observed).

## Mock data

Handler module: `shared/services/test/handlers/applicants.handlers.ts` (dispatched via `shared/services/test/`; not imported from UI).

Persistence: `backend/applicants.json` through `applicantStore` — empty store for duplicate tests; new applicant appended on 201.

Example success body (`RegisterApplicantResponse`):

```json
{
  "applicant_id": 1,
  "user_id": 1,
  "application_status": "REGISTERED",
  "access": "<jwt>",
  "refresh": "<jwt>",
  "expires_in": 3600
}
```

Legacy alias: same handler and body on `POST /api/v1/applicants/`.

## API contracts

### Types

```typescript
import type { ApplicationStatus } from '@lms/types'; // REGISTERED on create

/** Wire body — mirrors RegisterApplicantRequest */
export interface RegisterApplicantRequest {
  full_name: string;
  cnic: string;
  email: string;
  mobile: string;
  province: string;
  gender: string;
  disability: string;
  segment: string;
  heard_about: string;
}

export interface RegisterApplicantResponse {
  applicant_id: number;
  user_id: number;
  application_status: ApplicationStatus;
  access: string;
  refresh: string;
  expires_in: number;
}

/** Error bodies map to ErrorEnvelope via toEnvelope — codes include DUPLICATE_CNIC, DUPLICATE_EMAIL, DUPLICATE_MOBILE, VALIDATION_FAILED, NETWORK_ERROR */
export interface RegistrationValidationError {
  code: 'VALIDATION_FAILED';
  message: string;
  field_errors: Record<string, string>;
}
export interface RegistrationDuplicateError {
  code: 'DUPLICATE_CNIC' | 'DUPLICATE_EMAIL' | 'DUPLICATE_MOBILE';
  message: string;
}
```

Canonical definitions live in `shared/api/request-models/register-applicant.request.ts` and `shared/api/response-models/register-applicant.response.ts`. Django parallel registration uses `RegistrationSerializer` / `RegistrationResponseSerializer` (`apps/backend/registration/serializers/registration.py`) — wire field `disability` on the mock request is not the same name as Django `is_person_with_disability`; product parity is unresolved (Open Questions).

### HTTP (mock-first consumer)

| Method | Path | Request | Success (201) | Error status | Error body |
|--------|------|---------|---------------|--------------|------------|
| POST | `/api/v1/register/applicant/` | `RegisterApplicantRequest` | `RegisterApplicantResponse` | 409 | `RegistrationDuplicateError` |
| POST | `/api/v1/register/applicant/` | `RegisterApplicantRequest` | `RegisterApplicantResponse` | 422 | `RegistrationValidationError` |
| POST | `/api/v1/applicants/` | `RegisterApplicantRequest` | `RegisterApplicantResponse` | 409 / 422 | same |

Checked: A-01 currently uses the Node mock API. No Django registration endpoint is consumed by this flow; Django backend integration and parity remain unresolved.

Checked: `apps/backend/registration/views/registration.py:24-44` — Django parallel `POST` (201 success shape via `RegistrationResponseSerializer`; error envelopes not cited here).

Client network failure is synthesized in `httpClient` / `errorHandler` as `NETWORK_ERROR` (`shared/services/request/httpClient.ts:72`) without an HTTP status row.

## Split

Status: Not split

## Not split because

A-01 is one student screen at `/apply/register`: entry shell, single-page registration form, client validation, submit with in-flight guard, server and network error handling, success navigation to Eligibility, Sign in, and reload persistence. Requirements R-A01-01 through R-A01-10 share one route, one endpoint contract, and one state machine; none can merge to the default branch as a smaller releasable behaviour without leaving a broken or user-visible half-flow. Delivery already tracks the screen as one unit (`A01-tasks.md`).