# C-012 — Tasks

**Design final:** C-012 matches the requirements  
**Branch:** `feat/course-catalog-api` · **Spec:** `docs/screens/student/C-012-student-catalog-ui.md`

## Code fit

```mermaid
flowchart LR
  types["shared-types · exists · catalog-course.types.ts"]
  api["shared/api · exists · catalog-courses.response.ts"]
  svc["shared/services · net-new · catalogCoursesHandler + API_URL.CATALOG"]
  mock["shared/services/test · net-new · catalogCourses.handlers"]
  app["student-portal · net-new · features/catalog"]
  types --> api --> svc
  mock --> svc
  svc --> app
  l01["student-portal · extend · my-courses-navigation + course-entry route"]
```

## Tasks

- [x] ### C012-0 — shared/services + mock + student-portal: published catalog handler, mock GET routes, `/courses` list page, and relocate learner course-entry off `/courses/*`
R-C01-01, R-C01-03, R-C01-04, R-C01-05, R-C01-06, R-C01-07, R-C01-08, R-C01-09, R-C01-10, R-C01-11, R-C01-12, R-C01-13, R-C01-15, R-C01-21 · ~ `api_url.ts` (shared/services) + `handlers/catalogCoursesHandler.ts` (shared/services) + `test/handlers/catalogCourses.handlers.ts` (shared/services/test) + `backend/catalog_courses.json` (repo-root mock fixture, optional inline seed) + `features/catalog/catalog-list-page.component.ts` (student-portal) + `features/catalog/catalog-navigation.ts` (student-portal) ~ `app.routes.ts` (student-portal) ~ `features/my-courses/my-courses-navigation.ts` (student-portal) ~ `features/courses/course-entry-stub.component.ts` (student-portal) · tests `handlers/catalogCoursesHandler.spec.ts` (shared/services), `catalog-list-page.spec.ts` (student-portal), `my-courses-page.spec.ts` (student-portal) · deps ← C011-0
Try: Restart mock API if needed; open `/courses` without signing in. See: **Course catalog** heading; loading then cards (or empty or error with **Retry**); each card shows title, vendor, VUE when present, passing grade label; cards ordered by API sort; **Apply** opens `/apply/register?course_id=` for that course; no draft/archived rows. L-01 **Begin/Resume** lands on `/course-entry/:courseEntryId` (not `/courses/...`). Contract: `CatalogCoursesPageResponse` / `CatalogCourse`; `getCatalogCoursesPage()` envelope.

- [x] ### C012-1 — student-portal: `/courses/:courseId` detail page with loading, ready, error, not-found, View from list, and Apply on detail
R-C01-02, R-C01-14, R-C01-16, R-C01-17, R-C01-18, R-C01-19, R-C01-20 · + `features/catalog/catalog-detail-page.component.ts` (student-portal) ~ `catalog-navigation.ts` (student-portal) ~ `app.routes.ts` (student-portal) · tests `catalog-detail-page.spec.ts` (student-portal), `catalog-list-page.spec.ts` (student-portal)
Try: From `/courses`, tap **View** on a card (or open `/courses/:courseId` for a published id). See: detail loading then title, vendor, description when present, VUE when present, passing grade; **Apply** → `/apply/register?course_id=`; invalid/unpublished id shows not available without draft body; detail error offers **Retry**; link back to `/courses`. Contract: `CatalogCourseDetailResponse`; `getCatalogCourseById()`.

## E2E deferrals

- Guest opens `/courses` — loading then ready, empty, or error with retry
- Guest uses list **Apply** — register URL carries `course_id`
- Guest opens `/courses/:courseId` — detail loading, ready, error, or not found
- Guest uses detail **Apply** — register URL carries `course_id`
- L-01 regression — Begin/Resume uses `/course-entry/...` not public catalog path

## Completed

### C012-0 — done (implementation)

**Shipped:** `catalogCoursesHandler`, mock catalog routes, `backend/catalog_courses.json`, `/courses` list page, `course-entry` route relocation.

**Verify:** `npx tsx --test shared/services/handlers/catalogCoursesHandler.spec.ts apps/student-portal/src/app/features/catalog/catalog-list-page.spec.ts` + `npx ng build student-portal --configuration=development`. Manual: `npm run mock-api` + `npm run student:dev` → `http://localhost:4200/courses`.

### C012-1 — done

**Shipped:** `/courses/:courseId` detail page (loading, ready, error, not found); list **View**; detail **Apply**; `catalogDetailRoute`; `getCatalogCourseById` wiring.

**Review focus:** `isCatalogCourseNotAvailable` separates DetailNotFound vs DetailError; description/VUE conditional; route order `/courses` before `:courseId`.

**Human look:** **View** or direct URL on published id → fields + **Apply** query; id `3` draft → “not available”; stop mock → **Retry** on detail; back link to `/courses`.

**Patterns:**
- Detail phases in `catalog-detail-view.model.ts` (same as list view model).
- `(click)` on `lms-button` — no `pressed` output on `LmsButtonComponent`.
- Colocated `*.spec.ts` via `npx tsx --test`.

**Touch:** student-portal (catalog)

## Feature check

- C012-0: saved `apps/e2e/tests/student-portal/screens/C-012-student-catalog-ui-C012-0.spec.ts` (+ API exam `shared/services/handlers/catalogCourses.feature-check.spec.ts` via `npx tsx --test`)
- C012-1: saved `apps/e2e/tests/student-portal/screens/C-012-student-catalog-ui-C012-1.spec.ts` (+ detail rows in `catalogCourses.feature-check.spec.ts` via `npx tsx --test`)

## Human verify

- C012-0 — **Empty** list (R-C01-10): mock fixture always has published rows; zero-course empty message not asserted in saved scripts — `catalog-list-page.component.html`
- C012-0 — **List error + Retry** (R-C01-11, R-C01-12): abort/stop mock probe only (throwaway); saved script does not re-run fault injection — `catalog-list-page.component.ts`
- C012-0 — **Mock API stale on :3000**: restart `npm run mock-api` after new catalog routes or exams get `NOT_FOUND` — `catalogCourses.handlers.ts`
- C012-1 — **Detail error + Retry** (R-C01-18): fault injection not in saved script — `catalog-detail-page.component.ts`

## Scenarios

### C012-0

Task commit: *uncommitted working tree* (grade this run). **not reviewed** (fresh-agent scenario audit skipped — catalog + student-portal diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `/courses` | Given guest; Do open `/courses` and wait for catalog GET | **Course catalog** heading; published card fields (title, vendor, VUE, passing grade); **Apply** → `/apply/register?course_id=` | R-C01-05–09, R-C01-21; Try/See | scenario | browser |
| QA-02 | `/courses` | Given no session; Do navigate to `/courses` | Stays on catalog; no sign-in heading | R-C01-01, R-C01-03 | scenario | browser |
| QA-03 | `GET …/catalog/courses/` | Given mock seed; Do unauthenticated GET list | `CatalogCoursesPageResponse`; published rows only; wire keys | R-C01-15; Contract | unit | api |
| QA-04 | `GET …/catalog/courses/:id/` | Given draft id; Do GET detail | 400; no public body | R-C01-15; mock handler | unit | api |
| QA-05 | navigation | Given course entry id; Do `courseEntryRoute` | `/course-entry/:id` (not `/courses/...`) | L-01 relocation; Try/See | unit | api |
| QA-06 | `/courses` | Given zero published courses | Empty message; no cards | R-C01-10 | none | human |
| QA-07 | `/courses` | Given failed catalog GET; Do **Retry** | Error then reload (throwaway probe only) | R-C01-11, R-C01-12 | none | browser |

**Needs no QA:** `catalog_courses.json` fixture data only; builder colocated `catalog-list-page.spec.ts` / `catalogCoursesHandler.spec.ts` (not the exam).

### C012-1

Task commit: `dfdb4c2` (grade this run). **not reviewed** (fresh-agent scenario audit skipped — detail page diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `/courses` → detail | Given guest on list; Do **View** on published card | Detail title, vendor, description when set, VUE when set, passing grade; back link; **Apply** → `course_id` query | R-C01-14, R-C01-17, R-C01-20; Try/See | scenario | browser |
| QA-02 | `/courses/:courseId` | Given no session; Do open published id | Detail ready without sign-in | R-C01-02, R-C01-03 | scenario | browser |
| QA-03 | `/courses/:courseId` | Given draft/unpublished id `3`; Do open URL | “Not available”; no draft title body | R-C01-19 | scenario | browser |
| QA-04 | `GET …/catalog/courses/:id/` | Given published id `1`; Do GET detail | 200; `CatalogCourseDetailResponse` incl. description | Contract; `getCatalogCourseById` | unit | api |
| QA-05 | navigation | Given published course; Do `catalogDetailRoute` | `/courses/:id` | R-C01-14 | unit | api |
| QA-06 | detail | Given failed detail GET; Do **Retry** | Error then reload (throwaway probe only) | R-C01-18 | none | human |

**Needs no QA:** `catalog-detail-page.component.css`; builder `catalog-detail-page.spec.ts` (not the exam).

## Verification

Status: PASS  
Blocking: `none`  
Pending: C012-0 empty list; list/detail error + Retry; mock API restart — `## Human verify`  
Notes: no `git reflog` rebase after feature-check `c11e0eb` (2026-12-17). Suite run aligned `L-01-my-courses-L01-2.spec.ts` Begin URL to `/course-entry/` (C012-0 relocation).

### Suite gates

| Gate | Command | Result |
|------|---------|--------|
| Feature-diff subset (tsx) | `npx tsx --test shared/services/handlers/catalogCourses.feature-check.spec.ts shared/services/handlers/catalogCoursesHandler.spec.ts apps/student-portal/src/app/features/catalog/catalog-list-page.spec.ts apps/student-portal/src/app/features/catalog/catalog-detail-page.spec.ts apps/student-portal/src/app/features/my-courses/my-courses-page.spec.ts` | 23 passed |
| Typecheck | `npx ng build student-portal --configuration=development` | pass |
| E2E suite | `npx playwright test --config apps/e2e/playwright.config.ts --project=student-portal` | 12 passed |
| Regression gate | `none` — `testing.md` names no fixture regression script; catalog mock in tsx subset | n/a |

**Subset not run:** `ng test student-portal` (no Karma target); Django `courses` backend; other Playwright projects; admin-portal suites.

**Full suite keys (paste):** `typecheck` → `npx ng build student-portal --configuration=development`; `e2e_test` → `npx playwright test --config apps/e2e/playwright.config.ts --project=student-portal`.

### E2E deferrals

| Deferral | Mapping | Result |
|----------|---------|--------|
| Guest opens `/courses` — ready path | `C-012-student-catalog-ui-C012-0.spec.ts` Try/See | passed |
| Guest opens `/courses` — empty or error + retry | C012-0 Human verify (empty + list Retry) | **manual pending** |
| Guest uses list **Apply** | C012-0 Playwright Try/See | passed |
| Guest opens `/courses/:courseId` | C012-1 Playwright (View, direct URL, not found) | passed |
| Guest uses detail **Apply** | C012-1 Playwright Try/See | passed |
| L-01 **Begin/Resume** → `/course-entry/...` not `/courses/...` | tsx `my-courses-page.spec.ts` + `L-01-my-courses-L01-2.spec.ts` R-L01-25/26 | passed |

### Acceptance coverage

| Task | Try/See bullet | Check |
|------|----------------|-------|
| C012-0 | Guest list heading, cards, fields, sort, published-only | C012-0 Playwright + tsx list/handler |
| C012-0 | List **Apply** → register `course_id` | C012-0 Playwright |
| C012-0 | Empty / error + Retry | **Pending** — Human verify |
| C012-0 | `courseEntryRoute` off `/courses/` | tsx `my-courses-page.spec.ts` |
| C012-0 | `getCatalogCoursesPage` contract | `catalogCourses.feature-check.spec.ts` |
| C012-1 | **View** → detail fields + **Apply** | C012-1 Playwright Try/See |
| C012-1 | Direct guest detail URL | C012-1 Playwright R-C01-02 |
| C012-1 | Not available id | C012-1 Playwright R-C01-19 |
| C012-1 | Detail error + Retry | **Pending** — Human verify |
| C012-1 | Back to `/courses` | C012-1 Playwright Try/See (link) |
| C012-1 | `getCatalogCourseById` contract | `catalogCourses.feature-check.spec.ts` |

### Requirements traceability

| ID | Satisfied by | Checked by |
|----|----------------|------------|
| R-C01-01 | `catalog-list-page`, route `/courses` | C012-0 Playwright |
| R-C01-02 | `catalog-detail-page`, route `/courses/:courseId` | C012-1 Playwright |
| R-C01-03 | no guard on catalog routes | C012-0/1 Playwright (no sign-in) |
| R-C01-04 | list loading copy | C012-0 Playwright (waits past loading) |
| R-C01-05–09 | list card template | C012-0 Playwright |
| R-C01-10 | empty phase | **Pending** Human verify |
| R-C01-11–12 | list error + Retry | **Pending** Human verify |
| R-C01-13 | `orderCatalogCourses` | tsx `catalog-list-page.spec.ts` |
| R-C01-14 | **View** + `catalogDetailRoute` | C012-1 Playwright; tsx navigation |
| R-C01-15 | mock published-only list | tsx feature-check + handler |
| R-C01-16 | detail loading copy | C012-1 Playwright |
| R-C01-17 | detail ready fields | C012-1 Playwright |
| R-C01-18 | detail error + Retry | **Pending** Human verify |
| R-C01-19 | `isCatalogCourseNotAvailable` | C012-1 Playwright |
| R-C01-20–21 | `applyRegisterRoute` list + detail | C012-0/1 Playwright |

### Legacy parity

None — new behaviour (parent C-01); L-01 learner stub path relocation is in-scope for C012-0.

### Contract drift

Reconciled: spec `Checked:` and **Status** `shipped` on `C-012-student-catalog-ui.md` and `docs/screens/INDEX.md`.

## Registry updates

Nothing durable — public catalog routes and `course-entry` split are in spec + `catalog-navigation.ts`; terminology/data-model already list Course catalog.

## E2E done

**E2E:** pass — `npx playwright test --config apps/e2e/playwright.config.ts --project=student-portal`  
**Regression gate:** `none` — no named regression script; catalog + learner navigation covered in feature-diff tsx subset.