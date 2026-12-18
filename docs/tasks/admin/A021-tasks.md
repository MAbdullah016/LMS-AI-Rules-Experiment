# A-021 — Tasks

**Design final:** no layout  
**Branch:** `feat/A-021-applicant-application-api` · **Spec:** `docs/screens/admin/A-021-applicant-application-api.md`

## Code fit

```mermaid
flowchart LR
  types["shared-types · extend · types/applicant/applicant.types.ts"]
  apiReq["shared/api · extend · register-applicant.request.ts"]
  apiRej["shared/api · net-new · reject-application.request.ts"]
  be["apps/backend · extend · applicants/"]
  courses["apps/backend · exists · courses/ GetCourseUseCase published read"]
  types --> apiReq
  apiReq -.wire parity.-> be
  courses -.published check.-> be
```

## Tasks

- [x] ### A021-0 — shared/types + shared/api + apps/backend: extend applicants persistence and guest register with **course_id**, **pending** status, published-course validation, and unit tests
R-A021-01, R-A021-02, R-A021-03, R-A021-04, R-A021-05, R-A021-06, R-A021-16, R-A021-17, R-A021-18, R-A021-19 · ~ `types/applicant/applicant.types.ts` (shared/types) ~ `api/request-models/register-applicant.request.ts` (shared/api) ~ `validation/schemas/register-applicant.schema.ts` (shared/validation) ~ `applicants/models/applicant.py` + migration (apps/backend) ~ `domain/entities/applicant.py` ~ `domain/application/usecases/register_applicant.py` ~ `domain/application/usecases/boundaries/register_applicant_boundaries.py` ~ `domain/application/interfaces/register_applicant_data.py` ~ `infrastructure/repository/memory/applicant.py` ~ `infrastructure/repository/djangodb/applicant.py` ~ `operations/applicant.py` ~ `views/applicant.py` ~ `serializers/applicant.py` ~ `infrastructure/error_list/applicant_error_list.py` · tests `applicants/tests/unit/test_applicant_entity.py` (apps/backend), `applicants/tests/unit/test_register_applicant.py` (apps/backend), `applicants/tests/unit/test_applicant_views.py` (apps/backend) · deps ← C011-0
Try: Guest `POST /api/v1/applicants/` with demographics + **course_id** for a **published** course → 201, **application_status** **pending**, **course_id** stored; missing **course_id** or unpublished/draft **course_id** → rejected; duplicate CNIC/email/mobile → conflict; response may include interim applicant JWT pair; no `users` row created. Superuser register path unchanged when `user_id` present. See: memory-backed unit tests green; domain package has no Django/DRF imports. Contract: `RegisterApplicantRequest` (+ **course_id**), `RegisterApplicantResponse` / `ApplicationStatus` includes **pending**; `GetCourseUseCase.get_published_course_by_id` used from register use case.

- [ ] ### A021-1 — apps/backend: approve and reject **pending** applications (dedicated use cases and HTTP routes)
R-A021-07, R-A021-08, R-A021-09, R-A021-11 · + `domain/application/usecases/approve_application.py` + `reject_application.py` (apps/backend) ~ `domain/application/usecases/boundaries/applicant_boundaries.py` + `views/applicant_approve.py` + `views/applicant_reject.py` ~ `urls.py` ~ `serializers/applicant.py` · tests `applicants/tests/unit/test_approve_application_usecase.py` (apps/backend), `applicants/tests/unit/test_reject_application_usecase.py` (apps/backend), `applicants/tests/unit/test_applicant_views.py` (apps/backend) · deps ← A021-0
Try: Superuser `POST /api/v1/applicants/<id>/approve/` on **pending** row → **approved**; `POST …/reject/` with `{ "reason": "…" }` → **rejected** + **rejection_reason**; approve/reject on non-pending → rejected; non-superuser → forbidden. No user account created. See: status transitions only via use cases, not generic PUT. Contract: `ApplicantDetail` wire includes **application_status**; `RejectApplicationRequest`.

- [ ] ### A021-2 — apps/backend + shared/types + shared/api: admin list **pending** filter, detail **course_id**, link-to-user use case, and admin maintain regression tests
R-A021-10, R-A021-12, R-A021-13, R-A021-14, R-A021-15 · ~ `domain/application/usecases/get_applicant.py` ~ `domain/application/usecases/update_applicant.py` + `link_applicant_to_user.py` (apps/backend) ~ `views/applicant.py` ~ `serializers/applicant.py` · tests `applicants/tests/unit/test_get_applicant.py` (apps/backend), `applicants/tests/unit/test_update_applicant.py` (apps/backend), `applicants/tests/unit/test_link_applicant_to_user.py` (apps/backend), `applicants/tests/unit/test_create_applicant.py` (apps/backend), `applicants/tests/unit/test_applicant_views.py` (apps/backend) · deps ← A021-1
Try: Superuser `GET /api/v1/applicants/?status=pending` returns only pending rows; `GET /api/v1/applicants/<id>/` includes **course_id**; **LinkApplicantToUserUseCase** sets **user_id** on **approved** applicant with null **user_id** and rejects wrong status; **CreateApplicantUseCase** / **UpdateApplicantUseCase** regressions; **PUT** cannot bypass approve/reject/link for status workflow. See: paginated filter and link rules in use case tests. Contract: `ApplicantDetail` with **course_id**; list pagination unchanged shape.

## States not reached

- **Linked** — entered via **LinkApplicantToUserUseCase** in A021-2; no HTTP-only layout frame (HTTP API gate).

## Completed

### A021-0 — done

**Shipped:** Guest **RegisterApplicantUseCase** requires **course_id**, validates via **GetCourseUseCase.get_published_course_by_id**, defaults **PENDING**, persists **course_id**; duplicate CNIC/email/mobile conflicts covered in unit tests. Guest HTTP **POST** returns 201 with **PENDING**, JWT pair, and `course_id`; missing `course_id` → 400; superuser `user_id` create path regression in view tests. Shared `course_id` on register request/types/schema (`register-applicant.schema.spec.ts`); handler + register page read `course_id` from catalog query. Domain import scan test; entity/repo/model/migration wired for `course_id` (and `rejection_reason` on model for later tasks).

**Review focus:** Mock applicant handler still uses legacy **ELIGIBLE** without `course_id`; register success still routes to `/apply/eligibility`; `RegisterApplicantResponse` type may omit `course_id` though API returns it.

**Human look:**
- **New types:** none
- **New saved keys or fields:** `course_id` on applicant entity/model; `rejection_reason` on model; `courseId` on `ApplicantRegistration`
- **New public functions:** none

**Patterns:**
- Published course check only through **courses** use case from applicants register flow
- Guest register boundary sets **PENDING** and **course_id** on the entity
- Catalog **apply** passes `course_id` query param into register submit payload

**Touch:** `shared/types`, `shared/api`, `shared/validation`, `shared/services`, `apps/backend`, `apps/student-portal` (register wire-only)

## E2E deferrals

- Guest POST register with published **course_id** → **pending** application stored
- Guest register missing **course_id** or unpublished course → rejected
- Guest duplicate CNIC/email/mobile → conflict
- Superuser approve **pending** → **approved**
- Superuser reject **pending** with reason → **rejected**
- Approve/reject non-pending → rejected
- Non-superuser admin routes → forbidden
- Superuser GET list with `status=pending` filter
- Link approved applicant to user via use case (auth caller stub OK in unit tests)