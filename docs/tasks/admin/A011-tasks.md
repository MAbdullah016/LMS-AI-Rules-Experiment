# A-011 — Tasks

**Design final:** no layout  
**Branch:** `feat/course-catalog-api` · **Spec:** `docs/screens/admin/A-011-courses-admin-api.md`

## Code fit

```mermaid
flowchart LR
  types["shared-types · net-new · types/course/admin-catalog-course.types.ts"]
  api["shared/api · net-new · admin-catalog responses + catalog-course-admin.requests"]
  be["apps/backend · extend · courses/"]
  types --> api
  api -.wire parity.-> be
  c011["apps/backend · exists · courses/ C-011 public read"] --> be
```

## Tasks

- [x] ### A011-0 — shared/types + shared/api + apps/backend: extend `courses` with administrator list/detail (all statuses), create, update, archive HTTP, use cases, repo updates, and unit tests
R-A01-01, R-A01-04, R-A01-11, R-A01-12, R-A01-13, R-A01-15, R-A01-16, R-A01-17, R-A01-20, R-A01-21, R-A01-22 · + `types/course/admin-catalog-course.types.ts` (shared/types) + `response-models/admin-catalog-courses.response.ts` (shared/api) + `request-models/catalog-course-admin.requests.ts` (shared/api) ~ `shared/types/index.ts` ~ `shared/api/index.ts` ~ `courses/domain/application/usecases/get_course.py` + `create_course.py` + `put_course.py` + `archive_course.py` (apps/backend) ~ `courses/domain/application/usecases/boundaries/course_boundaries.py` ~ `courses/infrastructure/repository/memory/course.py` ~ `courses/infrastructure/repository/djangodb/course.py` ~ `courses/operations/course.py` + `views/admin_course.py` + `views/admin_archive_course.py` + `serializers/course.py` ~ `courses/urls.py` ~ `courses/infrastructure/error_list/course_error_list.py` · tests `courses/tests/unit/test_get_course_usecase.py` (apps/backend), `courses/tests/unit/test_create_course_usecase.py` (apps/backend), `courses/tests/unit/test_put_course_usecase.py` (apps/backend), `courses/tests/unit/test_archive_course_usecase.py` (apps/backend), `courses/tests/unit/test_admin_course_views.py` (apps/backend) · deps ← C011-0
Try: As operator (superuser JWT), `GET /api/v1/admin/courses/` shows draft, published, and archived rows; `GET …/admin/courses/<id>/` for each status; `POST …/admin/courses/` without status stores **draft**; `PUT` sets **published**; `PUT` with status **archived** rejected; `POST …/archive/` archives via use case only; no `DELETE`. Without operator permission, admin routes reject and do not mutate. Public `GET /api/v1/catalog/courses/` unchanged. See: `AdminCatalogCourse` wire includes **slug** on admin responses only; `CreateCourseUseCase` / `PutCourseUseCase` / `ArchiveCourseUseCase` boundaries; no enroll/applicant/user side effects. Contract: `AdminCatalogCoursesPageResponse`, `AdminCatalogCourseDetailResponse`, `CatalogCourseCreateRequest`, `CatalogCourseUpdateRequest` per spec API contracts; Python admin serializers aligned.

## E2E deferrals

- Operator GET admin courses list — every status in paginated results
- Operator GET admin course by id — draft, published, and archived bodies
- Non-operator or anonymous admin routes — rejected; no mutation applied
- Operator POST create course — defaults to draft when status omitted
- Operator PUT update course — may publish; cannot set archived (archived only via archive route)
- Operator POST archive course — status archived; no hard-delete endpoint

## Completed

### A011-0 — done (implementation)

**Shipped:** Admin catalog types; `GET|POST /api/v1/admin/courses/`, `GET|PUT …/<id>/`, `POST …/archive/`; `CreateCourseUseCase`, `PutCourseUseCase`, `ArchiveCourseUseCase`; extended `GetCourseUseCase` + repos.

**Verify:** `cd apps/backend` then `$env:REPOSITORY_BACKEND="MEMORY"; python manage.py test courses.tests.unit` → 41 OK.

## Feature check

- A011-0: saved `apps/backend/courses/tests/unit/test_a011_0_feature_check.py`

## Scenarios

### A011-0

Task commit: *uncommitted working tree* (grade this run). **not reviewed** (fresh-agent scenario audit skipped — backend-only diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `GET /api/v1/admin/courses/` | Given draft, published, archived rows; Do operator GET list | 200; `count` 3; all statuses in `results` | R-A01-04 | unit | api |
| QA-02 | `GET …/admin/courses/:id/` | Given each status id; Do operator GET detail | 200; `AdminCatalogCourse` fields incl. `slug` | R-A01-15 | unit | api |
| QA-03 | Admin routes | Given anonymous caller; Do GET list and POST create | 401/403; repo row count unchanged | R-A01-01 | unit | api |
| QA-04 | `POST …/admin/courses/` | Given operator; Do POST without `status` | 201; `status` **draft** | R-A01-11, R-A01-12 | unit | api |
| QA-05 | `PUT …/admin/courses/:id/` | Given operator; Do PUT `published` then PUT `archived` | publish 200; archived status 400 | R-A01-13, R-A01-22 | unit | api |
| QA-06 | `POST …/archive/` | Given published id; Do operator POST archive | 200; `status` **archived** | R-A01-16 | unit | api |
| QA-07 | `DELETE …/admin/courses/:id/` | Given operator; Do DELETE | 405 | R-A01-17 | unit | api |
| QA-08 | Regression (C-011) | Given mixed statuses; Do anonymous `GET /catalog/courses/` | 200; only published; no `slug` on wire | R-C01-22 | unit | api |

## Verification

Status: PASS  
Blocking: `none`  
Pending: none  
Notes: feature-check commit `e1b58ab`; admin **implementation** largely **uncommitted** (exam + tasks committed); subset uses working-tree paths from A011-0 meta + `## Feature check`.

### Suite gates

| Gate | Command | Result |
|------|---------|--------|
| Feature-diff subset (backend) | `cd apps/backend` then `$env:REPOSITORY_BACKEND="MEMORY"; python manage.py test courses.tests.unit` | 41 passed |
| Typecheck | Stack `typecheck` = `npx ng build {app}` — Metadata App is backend `courses` | n/a |
| E2E suite | Stack `e2e_test` Playwright `--project={app}` — no UI project for backend API | n/a — deferrals → `test_a011_0_feature_check.py` |
| Regression gate | `none` — no enrollment fixture / learner store changes | n/a |

**Subset ran:** `test_a011_0_feature_check.py`, `test_admin_course_views.py`, `test_create_course_usecase.py`, `test_put_course_usecase.py`, `test_archive_course_usecase.py`, `test_get_course_usecase.py` (via `courses.tests.unit`).  
**Not run:** full Django test tree; Playwright `student-portal`; C-011 `test_c011_0_feature_check.py` (covered in QA-08 regression row of A011 exam).

### E2E deferrals

| Deferral | Maps to | Result |
|----------|---------|--------|
| Operator GET admin list (all statuses) | `test_a011_0_feature_check.py` QA-01 | passed |
| Operator GET admin detail (each status) | QA-02 | passed |
| Non-operator rejected | QA-03 | passed |
| Operator POST create → draft default | QA-04 | passed |
| Operator PUT publish; PUT archived rejected | QA-05 | passed |
| Operator POST archive | QA-06 | passed |
| No hard-delete endpoint | QA-07 | passed |

### Acceptance coverage (A011-0 Try/See)

| Bullet | Check |
|--------|-------|
| Admin list/detail all statuses + slug | QA-01, QA-02; unit views |
| Permission gate | QA-03 |
| Create default draft; publish via PUT | QA-04, QA-05 |
| Archive only via archive route | QA-05, QA-06 |
| No DELETE | QA-07 |
| Public catalog unchanged | QA-08 |
| No enroll/applicant side effects | no cross-app calls in admin views; use-case-only mutations |

### Requirements traceability

| EARS | Code | Check |
|------|------|-------|
| R-A01-01 | `IsSuperUser` on admin views | QA-03 |
| R-A01-04 | `get_admin_courses_page` | QA-01 |
| R-A01-11 | `CreateCourseUseCase` | QA-04; `test_create_course_usecase.py` |
| R-A01-12 | create default draft | QA-04 |
| R-A01-13 | `PutCourseUseCase` publish | QA-05 |
| R-A01-15 | `get_course_by_id_for_admin` | QA-02 |
| R-A01-16 | `ArchiveCourseUseCase` + POST archive | QA-06 |
| R-A01-17 | no DELETE on views | QA-07 |
| R-A01-20 | catalog-only mutations | module boundary / scenarios |
| R-A01-21 | domain without Django imports | domain package layout |
| R-A01-22 | Put rejects archived status | QA-05 |

### Legacy parity

None — new behaviour (parent **A-01** legacy: none).

### Contract drift

None — spec **Checked** line matches 41 tests and implemented admin paths.

## Registry updates

Nothing durable — admin routes documented in `data-model.md` at decompose.

## E2E done

**E2E:** pass — `n/a` (backend API-only; deferrals covered by `courses.tests.unit` + `test_a011_0_feature_check.py`)  
**Regression gate:** none — no fixture or enrollment-store changes in this feature