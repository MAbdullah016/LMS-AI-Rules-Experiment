# A-01 — Tasks

**Design final:** A-01 matches the requirements
**Branch:** feat/A-01-apply-register · **Spec:** docs/screens/student/A-01-register.md

## Code fit

~~~mermaid
flowchart LR
  types["shared-types · extend · shared/types/applicant/applicant.types.ts + shared/api/register-applicant.*"]
  val["shared/validation · extend · shared/validation/schemas/register-applicant.schema.ts"]
  api["api-client · extend · shared/services/handlers/applicantHandler.ts + shared/services/test/handlers/applicants.handlers.ts"]
  app["student-portal · extend · apps/student-portal/…/register/ + apply-shell + app.routes.ts"]
  types --> val --> api --> app
~~~

## Tasks

- [x] ### A01-0 — shared/types + shared/api + shared/validation + shared/services + student-portal: extend apply register end-to-end to A-01 spec
R-A01-01,R-A01-02,R-A01-03,R-A01-04,R-A01-05,R-A01-06,R-A01-07,R-A01-08,R-A01-09,R-A01-10 · ~ `shared/api/request-models/register-applicant.request.ts` (shared/api) ~ `shared/api/response-models/register-applicant.response.ts` (shared/api) ~ `shared/validation/schemas/register-applicant.schema.ts` (shared/validation) ~ `shared/services/handlers/applicantHandler.ts` (shared/services) ~ `shared/services/test/handlers/applicants.handlers.ts` (shared/services) ~ `shared/services/api_url.ts` (shared/services) ~ `apps/student-portal/src/app/app.routes.ts` (student-portal) ~ `apps/student-portal/src/app/layouts/apply-shell/apply-shell.component.ts` (student-portal) ~ `apps/student-portal/src/app/features/apply/register/register.component.ts` (student-portal) ~ `apps/student-portal/src/app/features/apply/register/register.component.html` (student-portal) ~ `apps/student-portal/src/app/features/apply/apply-flow.service.ts` (student-portal) · tests `shared/validation/schemas/register-applicant.schema.test.ts` (shared/validation), `shared/services/test/applicants-register.test.ts` (shared/services), `apps/e2e/specs/student/A01-register.spec.ts` (e2e — `/feature-check`)
Try: From student dev (`student:dev`), open `/` → complete **Submit application** with a new CNIC; exercise client-invalid submit, duplicate CNIC, and successful path; use **Sign in** link once. See: Layout states **Browsing**, **ClientValidationFailed**, **AwaitingServer**, **ServerFieldErrors** or **FormError** as triggered; **Succeeded** continues to `/apply/eligibility` with applicant session and updated **Application status**; reload after abandon shows empty Register. Contract: `RegisterApplicantRequest`, `RegisterApplicantResponse`, `ApplicantRegistration`, envelope error codes from spec § API contracts; `ApplyFlowService.applicationStatus` after success.

Red run: 6 tests failed before the code — schema and mock registration tests did not exist; mock lacked `/api/v1/register/applicant/` and `user_id` on success body.

## Completed

### A01-0 — done
**Shipped:** Mock registration serves both `/api/v1/register/applicant/` and legacy `/api/v1/applicants/` with `user_id` on success; Node tests for `validateRegisterApplicant` and duplicate/validation envelopes; dev proxies target mock API `:3000`; student typecheck excludes `*.test.ts` under `shared/`.
**Review focus:** UI flow graded in `/feature-check` (no Playwright script yet); `applicantHandler` stores session `user_id` from applicant id not response field.
**Human look:**
- New types: none
- New saved keys or fields: none
- New public functions: `postRegisterApplicant` in `shared/services/test/handlers/applicants.handlers.ts`
**Patterns:** Dual mock route alias for handler `API_URL` vs legacy path; `npm run test:register-schema` / `test:applicants-register` gate scripts.
**Touch:** shared/validation, shared/services, student-portal (proxy/tsconfig only)

## Feature check

- A01-0: saved apps/e2e/specs/student/A01-register.spec.ts

## Human verify

- A01-0 — Outcomes exercised against the dev mock API (`shared/services/test/handlers/applicants.handlers.ts`), not deployed Django registration; confirm parity before release.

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
| QA-08 | POST register/applicant | Given empty applicants store. Do POST valid body to `/api/v1/register/applicant/`. | Then 201, `application_status` REGISTERED, `user_id` equals `applicant_id`. | Spec API contracts; commit d2ee107 handlers | scenario | api |
| QA-09 | POST register/applicant | Given CNIC already stored. Do POST same CNIC. | Then 409 `DUPLICATE_CNIC`. | R-A01-06 | scenario | api |
| QA-10 | POST register/applicant | Given invalid CNIC on wire. Do POST. | Then 422 `VALIDATION_FAILED` with `field_errors`. | R-A01-06 | scenario | api |
| QA-11 | POST applicants (legacy) | Given fresh CNIC/email. Do POST `/api/v1/applicants/`. | Then 201 with `user_id` on body. | Dual-route alias in applicants.handlers.ts | scenario | api |
| QA-12 | POST register/applicant | Given email on file. Do POST new CNIC same email. | Then 409 `DUPLICATE_EMAIL`. | R-A01-06 | scenario | api |
| QA-13 | POST register/applicant | Given mobile on file. Do POST new CNIC/email same mobile. | Then 409 `DUPLICATE_MOBILE`. | R-A01-06 | scenario | api |
| QA-14 | Apply — Register | Given valid form. Do submit while network to register endpoint aborts (probe). | Then form alert **Cannot reach the server**. | FormError / network note in States | none | browser |
| QA-15 | Apply — Register | Given valid form. Do submit while API returns 500 unmapped body (probe). | Then form-level alert shows server message. | FormError R-A01-06 | none | browser |

**Needs no QA:** `package.json` scripts (wiring); `tsconfig.server.json`, `tsconfig.app.json` excludes (build); `docs/context-registry/testing.md` (registry prose); `applicants-register.test.ts` / `register-applicant.schema.test.ts` (builder gates, separate exam file).

**Cannot be tested as-is:** none.

Fresh-agent scenario review: completed (legacy path + email/mobile duplicate API rows added).

## E2E deferrals

- Land on Register from `/`; submit valid registration; arrive on Eligibility with applicant session
- Client validation errors and focus on first invalid field
- Submitting state disables control and shows **Submitting…**
- Server duplicate and validation errors on fields or form alert; errors clear on edit
- Sign-in link from Register opens Sign in
- Reload after abandoning submit shows Register without restored draft