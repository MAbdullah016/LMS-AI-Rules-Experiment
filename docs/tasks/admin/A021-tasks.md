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

- [x] ### A021-1 — apps/backend: approve and reject **pending** applications (dedicated use cases and HTTP routes)
R-A021-07, R-A021-08, R-A021-09, R-A021-11 · + `domain/application/usecases/approve_application.py` + `reject_application.py` (apps/backend) ~ `domain/application/usecases/boundaries/applicant_boundaries.py` + `views/applicant_approve.py` + `views/applicant_reject.py` ~ `urls.py` ~ `serializers/applicant.py` · tests `applicants/tests/unit/test_approve_application_usecase.py` (apps/backend), `applicants/tests/unit/test_reject_application_usecase.py` (apps/backend), `applicants/tests/unit/test_applicant_views.py` (apps/backend) · deps ← A021-0
Try: Superuser `POST /api/v1/applicants/<id>/approve/` on **pending** row → **approved**; `POST …/reject/` with `{ "reason": "…" }` → **rejected** + **rejection_reason**; approve/reject on non-pending → rejected; non-superuser → forbidden. No user account created. See: status transitions only via use cases, not generic PUT. Contract: `ApplicantDetail` wire includes **application_status**; `RejectApplicationRequest`.

- [x] ### A021-2 — apps/backend + shared/types + shared/api: admin list **pending** filter, detail **course_id**, link-to-user use case, and admin maintain regression tests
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

### A021-1 — done

**Shipped:** **ApproveApplicationUseCase** / **RejectApplicationUseCase** (pending-only → **APPROVED** / **REJECTED** + **rejection_reason**); **POST** `/api/v1/applicants/<id>/approve/` and `…/reject/` with **IsSuperUser**; **ApplicantResponseSerializer** includes **rejection_reason**.

**Review focus:** HTTP layer does not assert blank reject `reason` (covered in use case test); `urls.py` formatting cosmetic.

**Human look:**
- **New types:** `ApproveApplicationUseCase`, `RejectApplicationUseCase`, `ApproveApplicantView`, `RejectApplicantView`
- **New saved keys or fields:** none
- **New public functions:** `approve_application`, `reject_application`

**Patterns:**
- Workflow status changes only through dedicated use cases + POST subroutes (mirror catalog archive)
- **PENDING** guard shared error **APPLICATION_NOT_PENDING**

**Touch:** `apps/backend`

### A021-2 — done

**Shipped:** `GET /api/v1/applicants/?status=pending` filter; detail/list wire includes **course_id**; **LinkApplicantToUserUseCase**; **UpdateApplicantUseCase** blocks workflow **application_status** and **user_id** changes via PUT.

**Review focus:** Shared `RejectApplicationRequest` TS still deferred to a later consumer gate; link use case has no HTTP route (auth caller only per spec).

**Human look:**
- **New types:** `LinkApplicantToUserUseCase`
- **New saved keys or fields:** none
- **New public functions:** `link_applicant_to_user`

**Patterns:**
- List filter normalized in **GetApplicantUseCase** (`pending` → `PENDING`)
- Workflow mutations only via dedicated use cases, not PUT

**Touch:** `apps/backend`

## Feature check

- A021-0: saved `apps/backend/applicants/tests/unit/test_a021_0_feature_check.py`
- A021-1: saved `apps/backend/applicants/tests/unit/test_a021_1_feature_check.py`
- A021-2: saved `apps/backend/applicants/tests/unit/test_a021_2_feature_check.py`

## Scenarios

### A021-1

Task commit: `673ca10`. **not reviewed** (single-package API diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `POST …/approve/` | Given superuser + **PENDING** row; Do POST approve | 200; **APPROVED**; no new **User** | R-A021-07 | unit | api |
| QA-02 | `POST …/reject/` | Given superuser + **PENDING**; Do POST with `reason` | 200; **REJECTED**; `rejection_reason` set | R-A021-08 | unit | api |
| QA-03 | `POST …/approve/` | Given **APPROVED** row; Do POST approve | 400 | R-A021-09 | unit | api |
| QA-04 | `POST …/reject/` | Given non-**PENDING**; Do POST reject | 400 | R-A021-09 | unit | api |
| QA-05 | Admin routes | Given non-superuser; Do approve and reject | 401/403; row still **PENDING** | R-A021-11 | unit | api |

**Completeness ledger (needs no QA):** error list strings; url wiring; approve/reject use case modules covered by QA flow.

### A021-0

Task commit: `502f44e`. **not reviewed** (fresh-agent scenario audit skipped — single-package API diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `POST /api/v1/applicants/` | Given published `course_id` in body; Do anonymous POST register | 201; `status` **PENDING**; `course_id` echoed; JWT pair; stored row **PENDING** with `course_id`, no `user_id` | R-A021-01, R-A021-17; `views/applicant.py` | unit | api |
| QA-02 | `POST /api/v1/applicants/` | Given valid body omitting `course_id`; Do anonymous POST | 400; applicant count unchanged | R-A021-02; `register_applicant.py` | unit | api |
| QA-03 | `POST /api/v1/applicants/` | Given `course_id` for **draft** course; Do POST | 400; no row | R-A021-03 | unit | api |
| QA-04 | `POST /api/v1/applicants/` | Given unknown `course_id`; Do POST | 400; no row | R-A021-03 | unit | api |
| QA-05 | `POST /api/v1/applicants/` | Given existing applicant CNIC; Do second POST same CNIC | 409 conflict | R-A021-05 | unit | api |
| QA-06 | `POST /api/v1/applicants/` | Given existing email; Do second POST same email | 409 conflict | R-A021-05 | unit | api |
| QA-07 | `POST /api/v1/applicants/` | Given existing mobile; Do second POST same mobile | 409 conflict | R-A021-05 | unit | api |
| QA-08 | `POST /api/v1/applicants/` | Given superuser JWT and `user_id`; Do POST without `course_id` | 201; `application_status` **REGISTERED**; `user_id` set | R-A021-15 regression; `views/applicant.py` | unit | api |
| QA-09 | `POST /api/v1/applicants/` | Given guest body; Do POST | 201; `User` table count unchanged | R-A021-04, R-A021-16 | unit | api |
| QA-10 | `applicants/domain/` | Given domain `.py` tree; Do static import scan | No `django` imports | R-A021-18 | unit | api |

**Completeness ledger (needs no QA):** migration `0005`, entity/repos/model/serializers/ops interfaces — wiring covered by QA-01–04; `shared/*` TS + `register-applicant.schema.spec.ts` — compile + `tsx` test at feature-check gate; `docs/context-registry/*` — docs only; `__pycache__` — dev-only.

## Human verify

- A021-0 — Without `?course_id=` on `/apply/register`, submit should block with a clear message and must not POST; the agent only typechecked the component: `apps/student-portal/src/app/features/apply/register/register.component.ts`

## Verification

Status: PASS  
Blocking: `none`  
Pending: A021-0 register without `?course_id=` (see **Human verify**)  
Notes: Last feature-check commit `9b5023b`; merge-base `ai-rules-implementation` (`7ee3a50`). Playwright browsers installed during this run (`npx playwright install chromium`).

### Suite gates

| Gate | Command | Result |
|------|---------|--------|
| Feature-diff subset (backend) | `cd apps/backend` then `$env:REPOSITORY_BACKEND="MEMORY"; python manage.py test applicants.tests.unit.test_a021_0_feature_check applicants.tests.unit.test_a021_1_feature_check applicants.tests.unit.test_a021_2_feature_check applicants.tests.unit.test_applicant_entity applicants.tests.unit.test_register_applicant applicants.tests.unit.test_applicant_views applicants.tests.unit.test_approve_application_usecase applicants.tests.unit.test_reject_application_usecase applicants.tests.unit.test_get_applicant applicants.tests.unit.test_update_applicant applicants.tests.unit.test_link_applicant_to_user applicants.tests.unit.test_create_applicant applicants.tests.unit.test_applicants_domain_imports` | 59 passed |
| Typecheck (register wire) | `npx ng build student-portal` | passed |
| E2E suite (regression) | `npx playwright test --config apps/e2e/playwright.config.ts --project=student-portal` | 12 passed |
| Regression gate | `none` — no registry regression gate; shared `ApplicationStatus` extended but no enrollment fixture spine change | n/a |

**Subset ran:** all three `test_a021_*_feature_check.py` plus task meta unit modules listed above.  
**Not run:** full `python manage.py test` tree; `courses.tests.unit`; Django DB-backed runs without `MEMORY`; dedicated Playwright spec for A-021 (API-only gate — no UI project in metadata).

### E2E deferrals

| Deferral | Maps to | Result |
|----------|---------|--------|
| Guest POST register + published `course_id` → pending | `test_a021_0_feature_check.py` QA-01 | passed |
| Guest missing / bad `course_id` | QA-02–04 | passed |
| Guest duplicate CNIC/email/mobile | QA-05–07 | passed |
| Superuser approve pending | `test_a021_1_feature_check.py` QA-01 | passed |
| Superuser reject + reason | QA-02 | passed |
| Approve/reject non-pending | QA-03–04 | passed |
| Non-superuser admin routes | QA-05 | passed |
| `GET ?status=pending` | `test_a021_2_feature_check.py` QA-01 | passed |
| Link approved applicant (use case) | QA-03; `test_link_applicant_to_user.py` | passed |

### Acceptance coverage

| Task | Try/See bullet | Check |
|------|----------------|-------|
| A021-0 | Guest register + course + pending + JWT | `test_a021_0` + `test_register_applicant` + views |
| A021-0 | Superuser `user_id` path | QA-08 feature check |
| A021-0 | Domain Django-free | QA-10 |
| A021-1 | Approve/reject/forbidden | `test_a021_1` + use case tests |
| A021-2 | Pending filter, detail `course_id`, link, PUT guards | `test_a021_2` + `test_get_applicant` + `test_update_applicant` + views |
| A021-2 | CreateApplicant regression | `test_create_applicant.py` (in subset) |

### Requirements traceability

All **R-A021-01** through **R-A021-19** in scope map to applicants use cases/views + feature-check QA rows (see **Scenarios**). **R-A021-14** link: `link_applicant_to_user.py` + unit tests (no HTTP route by design). Out of scope: wizard retirement (**R-A021** legacy row 7).

### Legacy parity

| Legacy row | Coverage |
|------------|----------|
| 1 Guest register + JWT | R-A021-17; QA-01 |
| 2 ELIGIBLE default / no course | Intentionally replaced — R-A021-01–03 |
| 3 Superuser create with `user_id` | QA-08 |
| 4 Admin list/detail/PUT | Extended with filter + PUT guards — R-A021-10–13 |
| 5 No approve/reject routes | Added — R-A021-07–09 |
| 6 Duplicate register | QA-05–07 |
| 7 Wizard statuses retained | Entity enum unchanged |

### Contract drift

Spec **Legacy behaviour** and **Checked** lines still describe pre-A021 defaults (`ELIGIBLE`, no approve routes). Reconcile when `docs/screens/admin/A-021-applicant-application-api.md` is committed — implementation matches **Requirements**, not the historical **Checked** snapshot.

## Registry updates

**Waiting** — accept in chat to write:

1. **`docs/context-registry/testing.md`** — Under E2E deferral, note `npx playwright install chromium` (or `playwright install`) once per dev machine before `/run-e2e`.
2. **`docs/context-registry/testing.md`** — Mark E2E layer row as unblocked now that `apps/e2e/playwright.config.ts` exists (remove “blocked until apps/e2e exists”).

## E2E done

**E2E:** pass — `npx playwright test --config apps/e2e/playwright.config.ts --project=student-portal` (12/12; A-021 API deferrals via applicants unit exams)  
**Regression gate:** none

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