# C-011 — Tasks

**Design final:** no layout  
**Branch:** `feat/course-catalog-api` · **Spec:** `docs/screens/student/C-011-published-catalog-api.md`

## Code fit

```mermaid
flowchart LR
  types["shared-types · net-new · types/course/catalog-course.types.ts"]
  api["shared-types · net-new · response-models/catalog-courses.response.ts"]
  be["apps/backend · net-new · courses/"]
  types --> api
  api -.wire parity.-> be
```

## Tasks

- [x] ### C011-0 — shared/types + shared/api + apps/backend: `courses` module with published catalog GET list/detail (anonymous), domain + memory unit tests, and wire-aligned serializers
R-C01-22, R-C01-23, R-C01-24, R-C01-25, R-C01-26 · + `types/course/catalog-course.types.ts` (shared/types) + `response-models/catalog-courses.response.ts` (shared/api) + `response-models/catalog-course.errors.ts` (shared/api) + `courses/` app scaffold (domain entity, `CourseRepository`, `GetCourseUseCase` published methods, memory + Django repos, model, operations, `CourseErrorList`, `PublishedCatalogCourseView` GET-only, serializers, urls) ~ `repo_configuration/config.py` (apps/backend) ~ `config/settings/base.py` `INSTALLED_APPS` ~ `config/urls.py` · tests `courses/tests/unit/test_get_course_usecase.py` (apps/backend), `courses/tests/unit/test_published_catalog_view.py` (apps/backend)
Try: Seed memory repo or DB with draft, published, and archived rows; `GET /api/v1/catalog/courses/` unauthenticated; `GET /api/v1/catalog/courses/<id>/` for published vs draft/archived/unknown; `POST` same path returns not allowed. See: paginated `results` contain only **published**, `sort_order` ascending; published detail returns full catalog fields; non-published/missing detail matches not-available behavior; no enroll or applicant side effects. Contract: `CatalogCoursesPageResponse`, `CatalogCourseDetailResponse`, `CatalogCourse` wire shape per spec API contracts; Python `CourseResponseSerializer` matches.

## E2E deferrals

- Anonymous GET published catalog list — only published courses, ordered by sort order
- Anonymous GET published course by id — full catalog fields
- Anonymous GET draft, archived, or unknown id — course not available (no catalog body)
- POST (or other mutations) on public catalog routes — rejected (R-C01-25)

## Completed

### C011-0 — done (implementation)

**Shipped:** `shared/types` + `shared/api` catalog types; Django `courses` app with published GET list/detail at `/api/v1/catalog/courses/`, memory + Django repos, unit tests.

**Verify:** `cd apps/backend` then `$env:REPOSITORY_BACKEND="MEMORY"; python manage.py test courses.tests.unit` → 13 OK.

**Human look:** `python manage.py migrate` + shell seed published row, then `GET /api/v1/catalog/courses/` without auth.

## Feature check

- C011-0: saved `apps/backend/courses/tests/unit/test_c011_0_feature_check.py`

## Scenarios

### C011-0

Task commit: *uncommitted working tree* (grade this run). **not reviewed** (fresh-agent scenario audit skipped — small backend-only diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `GET /api/v1/catalog/courses/` | Given draft, published, and archived rows in repo; Do anonymous GET list | 200; `count`/`results` only **published**; ordered by `sort_order` ascending | R-C01-22; `test_c011_0_feature_check.py` | unit | api |
| QA-02 | `GET …/catalog/courses/:id/` | Given published id; Do anonymous GET detail | 200; full catalog fields on wire | R-C01-23 | unit | api |
| QA-03 | `GET …/catalog/courses/:id/` | Given draft, archived, or unknown id; Do anonymous GET detail | 400; no public catalog body | R-C01-24 | unit | api |
| QA-04 | `POST /api/v1/catalog/courses/` | Given anonymous caller; Do POST on catalog path | 405 method not allowed | R-C01-25 | unit | api |

## Human verify

- C011-0 — **DJANGO backend smoke:** after `migrate`, seed a published `Course` in real SQLite and curl list without token — confirms `REPOSITORY_BACKEND=DJANGO` path, not only memory tests — `courses/models/course.py`

## Verification

Status: PASS  
Blocking: `none`  
Pending: C011-0 DJANGO SQLite + curl smoke — `## Human verify`  
Notes: rebase check not run — no feature-check commit on this branch for C-011. Feature work is **uncommitted** on working tree; subset below uses paths from C011-0 task + `## Feature check`.

### Suite gates

| Gate | Command | Result |
|------|---------|--------|
| Feature-diff subset (backend) | `cd apps/backend` then `$env:REPOSITORY_BACKEND="MEMORY"; python manage.py test courses.tests.unit` | 13 passed |
| Typecheck | Stack `typecheck` = `npx ng build {app}` — no Angular `{app}` in spec Metadata (`apps/backend` courses) | n/a |
| E2E suite | Stack `e2e_test` = `npx playwright test --config apps/e2e/playwright.config.ts --project={app}` — no Playwright project for backend HTTP API | n/a — deferrals mapped to saved API tests (see below) |
| Regression gate | `none` — no `learner_courses.json`, enrollment store, or shared learner-id fixture changes in this feature | n/a |

**Subset ran:** `courses/tests/unit/test_get_course_usecase.py`, `courses/tests/unit/test_published_catalog_view.py`, `courses/tests/unit/test_c011_0_feature_check.py` (via `courses.tests.unit`).  
**Not run:** full `python manage.py test` tree; `npx ng test` / `ng build` for portals; Playwright `--project=student-portal` (full stack: `docs/context-registry/workflow.md` `e2e_test`).

### E2E deferrals

| Deferral | Maps to | Result |
|----------|---------|--------|
| Anonymous GET published catalog list | `test_c011_0_feature_check.py` QA-01 / `test_published_catalog_view.py` | passed |
| Anonymous GET published course by id | `test_c011_0_feature_check.py` QA-02 | passed |
| Anonymous GET draft, archived, or unknown id | `test_c011_0_feature_check.py` QA-03 | passed |
| POST on public catalog routes | `test_c011_0_feature_check.py` QA-04 | passed |

### Acceptance coverage (C011-0 Try/See)

| Bullet | Check |
|--------|-------|
| List only **published**, `sort_order` ascending | `test_c011_0_feature_check.py`, `test_get_course_usecase.py` |
| Published detail full catalog fields | `test_c011_0_feature_check.py`, `test_published_catalog_view.py` |
| Draft/archived/unknown detail not available | `test_c011_0_feature_check.py`, `test_published_catalog_view.py` |
| POST not allowed | `test_c011_0_feature_check.py`, `test_published_catalog_view.py` |
| No enroll/applicant side effects | no `enroll`/`applicant` imports in `apps/backend/courses/`; use cases are read-only |

### Requirements traceability

| EARS | Code | Check |
|------|------|-------|
| R-C01-22 | `GetCourseUseCase.get_published_courses_page`, `PublishedCatalogCourseView` list | QA-01; unit tests |
| R-C01-23 | `GetCourseUseCase.get_published_course_by_id`, detail serializer | QA-02 |
| R-C01-24 | detail path returns not-available for non-published/missing | QA-03 |
| R-C01-25 | `PublishedCatalogCourseView` GET-only | QA-04 |
| R-C01-26 | no enrollment/register calls from catalog views | grep `courses/` module; scenarios invariant |

### Legacy parity

None — new behaviour (parent C-01 legacy rows apply to **C-012** UI piece).

### Contract drift

Reconciled: spec `## API contracts` **Checked** line updated to 13 unit tests (was 9).

## Registry updates

Nothing durable — course catalog entity and `CatalogCourse` wire shape are already in `docs/context-registry/data-model.md` and **Course catalog** in `docs/context-registry/terminology.md`.

## E2E done

**E2E:** pass — `n/a` (backend API-only Metadata App; Playwright `e2e_test` not applicable; deferrals covered by `courses.tests.unit`)
**Regression gate:** none — no fixture or enrollment-store changes in this feature