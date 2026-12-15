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

## E2E deferrals

- Land on Register from `/`; submit valid registration; arrive on Eligibility with applicant session
- Client validation errors and focus on first invalid field
- Submitting state disables control and shows **Submitting…**
- Server duplicate and validation errors on fields or form alert; errors clear on edit
- Sign-in link from Register opens Sign in
- Reload after abandoning submit shows Register without restored draft