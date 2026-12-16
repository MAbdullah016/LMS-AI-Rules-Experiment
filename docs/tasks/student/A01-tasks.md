# A-01 — Tasks

**Design final:** A-01 matches the requirements
**Branch:** feat/A-01-apply-register · **Spec:** docs/screens/student/A-01-register.md

## Code fit

~~~mermaid
flowchart LR
  types["shared-types · extend · shared/types/applicant/applicant.types.ts + shared/api/register-applicant.*"]
  val["shared/validation · extend · shared/validation/schemas/register-applicant.schema.ts + angular/applicant.validators.ts"]
  api["api-client · extend · shared/services/handlers/applicantHandler.ts"]
  mock["mock-data · extend · shared/services/test/handlers/applicants.handlers.ts + backend/applicants.json"]
  app["student-portal · extend · apply-shell + register + app.routes.ts + apply-flow.service.ts"]
  types --> val --> api --> mock
  api --> app
~~~

## Tasks

- [x] ### A01-0 — shared-types + shared/validation + api-client + mock-data + student-portal: mock-first applicant registration on Register (extend existing apply entry)
R-A01-01,R-A01-02,R-A01-03,R-A01-04,R-A01-05,R-A01-06,R-A01-07,R-A01-08,R-A01-09,R-A01-10 · ~ `shared/api/request-models/register-applicant.request.ts` (shared-types) ~ `shared/api/response-models/register-applicant.response.ts` (shared-types) ~ `shared/types/applicant/applicant.types.ts` (shared-types) ~ `shared/validation/schemas/register-applicant.schema.ts` (shared/validation) ~ `shared/services/handlers/applicantHandler.ts` (api-client) ~ `shared/services/test/handlers/applicants.handlers.ts` (mock-data) ~ `shared/services/api_url.ts` (api-client) ~ `apps/student-portal/src/app/app.routes.ts` (student-portal) ~ `apps/student-portal/src/app/layouts/apply-shell/apply-shell.component.ts` (student-portal) ~ `apps/student-portal/src/app/features/apply/register/register.component.ts` (student-portal) ~ `apps/student-portal/src/app/features/apply/register/register.component.html` (student-portal) ~ `apps/student-portal/src/app/features/apply/apply-flow.service.ts` (student-portal) · tests `shared/validation/schemas/register-applicant.schema.test.ts` (shared/validation), `shared/services/test/applicants-register.test.ts` (mock-data), `shared/services/test/a01-register-feature-check.test.ts` (mock-data), `apps/e2e/specs/student/A01-register.spec.ts` (e2e)
Try: Open `/` on student dev with Node mock API; submit valid new applicant; repeat with client-invalid submit, duplicate CNIC, edit-after-error, **Sign in**, and reload without success; optionally probe network/500 for form alert. See: **Browsing**, **ClientValidationFailed**, **AwaitingServer**, **ServerFieldErrors**, **FormError** (probe QA-14/15), **Succeeded** → Eligibility with **Registered** status; empty form after reload. Contract: `RegisterApplicantRequest`, `RegisterApplicantResponse`, `ApplicantRegistration`, `RegistrationDuplicateError`, `RegistrationValidationError` (spec § API contracts); mock `POST /api/v1/register/applicant/` (+ legacy `/api/v1/applicants/` alias); `ApplyFlowService.applicationStatus` after success. Runtime consumer is mock only — Django registration exists in-repo but is not consumed (spec § Checked).

## E2E deferrals

- Land on Register from `/`; shell **Not submitted** and Register step (Browsing)
- Client validation blocks submit and focuses first invalid field (ClientValidationFailed)
- Valid submit shows **Submitting…** then Eligibility with **Registered** (AwaitingServer → Succeeded)
- Duplicate or field validation errors on controls; errors clear on edit (ServerFieldErrors)
- Sign-in link navigates to Sign in from Register (Browsing)
- Reload after abandoning submit shows empty Register form (Browsing)

## Completed

### A01-0 — done
**Shipped:** Mock registration serves both `/api/v1/register/applicant/` and legacy `/api/v1/applicants/` with `user_id` on success; Node tests for `validateRegisterApplicant` and duplicate/validation envelopes; dev proxies target mock API `:3000`; student typecheck excludes `*.test.ts` under `shared/`.
**Review focus:** UI flow graded in `/feature-check` (saved Playwright); `applicantHandler` stores session from success response.
**Human look:**
- New types: none
- New saved keys or fields: none (mock appends `backend/applicants.json` rows via existing store)
- New public functions: `postRegisterApplicant` path in `applicants.handlers.ts`
**Patterns:** Dual mock route alias for handler `API_URL` vs legacy path; `npm run test:register-schema` / `test:applicants-register` / `test:a01-feature-check-api` gate scripts.
**Touch:** shared/validation, shared/services, student-portal (proxy/tsconfig only)

Red run: 6 tests failed before the code — schema and mock registration tests did not exist; mock lacked `/api/v1/register/applicant/` and `user_id` on success body.

## Feature check

- A01-0: saved `apps/e2e/specs/student/A01-register.spec.ts`

## Human verify

- A01-0 — Outcomes exercised against the Node mock API (`shared/services/test/handlers/applicants.handlers.ts`), not Django registration consumed by this flow; confirm parity before release (spec § Open Questions).

## Scenarios

### A01-0

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|---|---|---|---|---|---|
| QA-01 | Apply — Register | Given student dev with mock API. Do open `/`. | Then URL is Register; shell shows **Not submitted** and Register step 1; Sign in link visible. | R-A01-01, R-A01-02; proxy.conf.json → mock | scenario | browser |
| QA-02 | Apply — Register | Given Browsing. Do submit with empty required fields. | Then **This field is required** appears and focus is on the first invalid field. | R-A01-04 | scenario | browser |
| QA-03 | Apply — Register | Given valid new applicant data. Do submit **Submit application**. | Then control shows **Submitting…** disabled during POST; after 201, URL is Eligibility and sidebar status **Registered**. | R-A01-05, R-A01-08; applicants.handlers.ts route alias | scenario | browser |
| QA-04 | Apply — Register | Given CNIC already registered via API. Do submit same CNIC with new email. | Then CNIC shows duplicate message; remain on Register. | R-A01-06 | scenario | browser |
| QA-05 | Apply — Register | Given server error on CNIC. Do edit CNIC. | Then server CNIC message clears before next submit. | R-A01-07 | scenario | browser |
| QA-06 | Apply — Register | Given Browsing. Do click **Sign in**. | Then URL is `/sign-in`. | R-A01-09 | scenario | browser |
| QA-07 | Apply — Register | Given partially filled form, no submit. Do reload. | Then fields are empty (no draft restore). | R-A01-10 | scenario | browser |
| QA-08 | POST register/applicant | Given empty applicants store. Do POST valid body to `/api/v1/register/applicant/`. | Then 201, `application_status` REGISTERED, `user_id` equals `applicant_id`. | Spec API contracts | scenario | api |
| QA-09 | POST register/applicant | Given CNIC already stored. Do POST same CNIC. | Then 409 `DUPLICATE_CNIC`. | R-A01-06 | scenario | api |
| QA-10 | POST register/applicant | Given invalid CNIC on wire. Do POST. | Then 422 `VALIDATION_FAILED` with `field_errors`. | R-A01-06 | scenario | api |
| QA-11 | POST applicants (legacy) | Given fresh CNIC/email. Do POST `/api/v1/applicants/`. | Then 201 with `user_id` on body. | Dual-route alias in applicants.handlers.ts | scenario | api |
| QA-12 | POST register/applicant | Given email on file. Do POST new CNIC same email. | Then 409 `DUPLICATE_EMAIL`. | R-A01-06 | scenario | api |
| QA-13 | POST register/applicant | Given mobile on file. Do POST new CNIC/email same mobile. | Then 409 `DUPLICATE_MOBILE`. | R-A01-06 | scenario | api |
| QA-14 | Apply — Register | Given valid form. Do submit while network to register endpoint aborts (probe). | Then form alert **Cannot reach the server**. | FormError; probe only | none | browser |
| QA-15 | Apply — Register | Given valid form. Do submit while API returns 500 unmapped body (probe). | Then form-level alert shows server message. | FormError R-A01-06; probe only | none | browser |

**Needs no QA:** `package.json` scripts (wiring); tsconfig excludes (build); builder-only exam duplicates in `applicants-register.test.ts`.

**Cannot be tested as-is:** none.

## Verification

**Status:** PASS · **Blocking:** none · **Pending:** mock-vs-Django registration (`## Human verify` A01-0).

**Notes:** Feature-check commit `4cf66c7`; E2E 7/7 on `student-portal`.

### Suite

| Gate | Result | Command |
|------|--------|---------|
| Test subset | pass | see below |
| E2E | pass | `npm run e2e -- --project=student-portal` (7/7) |
| Regression | none | No regression gate in registry `testing` |

**Test subset:**

| File | Command |
|------|---------|
| `shared/validation/schemas/register-applicant.schema.test.ts` | `npm run test:register-schema` |
| `shared/services/test/applicants-register.test.ts` | `npm run test:applicants-register` |
| `shared/services/test/a01-register-feature-check.test.ts` | `npm run test:a01-feature-check-api` |
| `apps/e2e/specs/student/A01-register.spec.ts` | `npm run e2e -- --project=student-portal apps/e2e/specs/student/A01-register.spec.ts` |

### Requirements traceability

| ID | Code (primary) | Check |
|----|----------------|-------|
| R-A01-01 | `app.routes.ts` redirects | QA-01 / E2E |
| R-A01-02 | `apply-shell`, `portal-header` | QA-01 |
| R-A01-03 | `register.component` + constants | QA-01, E2E fill |
| R-A01-04 | `err()`, `focusFirstInvalid` | QA-02 |
| R-A01-05 | `submitting`, `registerApplicant` | QA-03 |
| R-A01-06 | `showServerError`, mock handlers | QA-04, QA-08–13; QA-14/15 probe |
| R-A01-07 | `form.valueChanges` | QA-05 |
| R-A01-08 | success nav + `applicationStatus` | QA-03 |
| R-A01-09 | Sign in link (Browsing verified) | QA-06 |
| R-A01-10 | No draft persistence | QA-07 |

## E2E done

**E2E:** pass — `npm run e2e -- --project=student-portal`

## Registry updates

### `docs/context-registry/data-layer.md` — **Waiting**

**Proposed:** Public applicant registration on both `POST /api/v1/register/applicant/` and legacy `POST /api/v1/applicants/` (same handler). **Evidence:** `applicants.handlers.ts`, `api_url.ts`.