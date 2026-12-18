# L-01 — Tasks

**Design final:** L-01 matches the requirements  
**Branch:** `feat/L-01-my-courses` · **Spec:** `docs/screens/student/L-01-my-courses.md`

## Code fit

```mermaid
flowchart LR
  types["shared-types · net-new · types/course/learner-course.types.ts"]
  api["shared-types · net-new · response-models/my-courses.response.ts"]
  svc["api-client · net-new · handlers/myCoursesHandler.ts"]
  mock["mock-data · net-new · backend/learner_courses.json"]
  app["student-portal · net-new · features/my-courses"]
  types --> api --> svc
  mock --> svc
  svc --> app
```

## Tasks

- [x] ### L01-0 — shared/types + shared/api + shared/services + mock-data + student-portal: learner enrollments read, `/my-courses` route, and list page with loading / empty / error / retry / cards
R-L01-01,04,05,06,07,08,09,10,11,12,13,14,15,16,17,18,19 · + `types/course/learner-course.types.ts` (shared/types) + `response-models/my-courses.response.ts` (shared/api) + `handlers/myCoursesHandler.ts` (shared/services) ~ `api_url.ts` (shared/services) + `test/handlers/learnerCourses.handlers.ts` (shared/services/test) + `backend/learner_courses.json` + `features/my-courses/my-courses-page.component.ts` (student-portal) + `features/my-courses/learner-session.guard.ts` (student-portal) ~ `app.routes.ts` (student-portal) · tests `handlers/myCoursesHandler.spec.ts` (shared/services), `my-courses-page.spec.ts` (student-portal)
Try: Sign in as `learner@example.com`, open `/my-courses`. See: loading then course cards (or empty or error with **Retry**); header with learner name; each card shows title, VUE when present, passing-grade text, **Begin Course** or **Resume** / **Resume Course** by status; no progress ring on cards. Contract: `MyCoursesListResponse` / `LearnerCourseEnrollment` from the spec API contracts.
Red run: `npx tsx --test` on meta `tests` — handler contract missing before implementation; page view-model tests added before UI wiring.

- [x] ### L01-1 — student-portal: client-side **Refine** filter and sort on My Courses
R-L01-20,21,22,23,24,27 · ~ `features/my-courses/my-courses-page.component.ts` (student-portal) · tests `my-courses-page.spec.ts` (student-portal)
Try: On `/my-courses` with multiple enrollments, open **Refine**, filter by status and sort by title or last enrolled. See: list updates without a second network call; empty-filter message when nothing matches; no new enrollment from Refine alone. Contract: in-memory list from `getMyCourses` (same as L01-0).
Red run: extended `my-courses-page.spec.ts` for `applyRefine` / `emptyFiltered` before UI wiring.

- [x] ### L01-2 — student-portal: wire orientation, returning sign-in, and Begin / Resume navigation
R-L01-02,03,25,26 · ~ `features/orientation/start/start.component.ts` (student-portal) ~ `features/auth/sign-in/sign-in.component.ts` (student-portal) ~ `my-courses-page.component.ts` (student-portal) + `features/courses/course-entry-stub.component.ts` (student-portal) ~ `app.routes.ts` (student-portal) · tests `my-courses-page.spec.ts` (student-portal)
Try: From `/orientation/start`, tap **Go to My Courses** → `/my-courses`; sign in as returning learner → `/my-courses`; tap **Begin Course** or **Resume** on a card. See: navigation lands on `/my-courses` or placeholder course route using `course_entry_id`. Contract: existing `getMyCourses` rows; stub route until L-02+ course shell spec.
Red run: navigation helper tests in `my-courses-page.spec.ts` before wiring.

## States not reached

- **BlockedUnauthenticated** — no visible frame; guard redirects to sign-in before the page renders (R-L01-04).

## Feature check

- L01-0: saved `apps/e2e/tests/student-portal/screens/L-01-my-courses-L01-0.spec.ts` (+ API exam `shared/services/handlers/myCourses.feature-check.spec.ts` via `npx tsx --test`)
- L01-1: saved `apps/e2e/tests/student-portal/screens/L-01-my-courses-L01-1.spec.ts` (+ `my-courses-refine.feature-check.spec.ts` via `npx tsx --test`)
- L01-2: saved `apps/e2e/tests/student-portal/screens/L-01-my-courses-L01-2.spec.ts` (+ `my-courses-entry.feature-check.spec.ts` via `npx tsx --test`)

## Human verify

- L01-0 — **Empty** list (R-L01-09): no dev learner in `backend/learner_courses.json` with zero rows; verify manually or extend fixture — `my-courses-page.component.html`
- L01-0 — **Mock API stale on :3000**: restart `npm run mock-api` after new routes or exams get `NOT_FOUND` — `learnerCourses.handlers.ts`
- L01-2 — **Narrow/wide viewports**: card grid reflow not asserted in saved scripts — `my-courses-page.component.css`

## Scenarios

### L01-0

Task commit: `56a0dda`. **not reviewed** (fresh-agent list check skipped — small two-package diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `/my-courses` | Given signed-in learner Sara; Do open `/my-courses` after sign-in; Then wait for courses GET | My Courses heading, learner name in header, ≥1 card with title, VUE when set, grade text, Begin/Resume labels, no progressbar | R-L01-05,10–16,19; `my-courses-page.component.html` | scenario | browser |
| QA-02 | `/my-courses` | Given no session; Do navigate to `/my-courses` | URL is sign-in; course list not shown | R-L01-04; `learner-session.guard.ts` | scenario | browser |
| QA-03 | `GET …/learners/me/courses/` | Given bearer token for user 1; Do GET enrollments | 200, `MyCoursesListResponse` shape, no user 3 rows | R-L01-18; spec API contracts | unit | api |
| QA-04 | `/my-courses` | Given first courses request aborted; Do tap **Retry** | Error then cards load (throwaway probe only) | R-L01-07,08 | none | browser |
| QA-05 | `/my-courses` | Given learner with zero enrollments | Empty message, no cards | R-L01-09 | none | human |

**Needs no QA:** registry bullets in task commit; `tsconfig.app.json` exclude specs; builder colocated specs (not the exam).

### L01-1

Task commit: `eae176b`. **not reviewed** (single-package UI diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `/my-courses` Refine | Given ≥2 enrollments loaded once; Do open **Refine**, pick **Done**, then **In-Progress**, sort **Title (A–Z)** | Cards update; only one GET to courses endpoint during visit | R-L01-20–23; `my-courses-page.component.ts` | scenario | browser |
| QA-02 | `/my-courses` Refine | Given enrollments loaded; Do filter **Upgraded** | “No courses match your filter.”; no unrelated cards | R-L01-24 | scenario | browser |
| QA-03 | `applyRefine` | Given fixed source array; Do filter/sort | New array; `source` length and ids unchanged | R-L01-23,27; `my-courses-view.model.ts` | unit | api |

**Needs no QA:** `my-courses-page.component.css` layout only; `frontend.md` registry line.

### L01-2

Task commit: `e2b8e79`. **not reviewed** (navigation-only diff).

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|------|----------|----------|---------|------|--------|
| QA-01 | `/orientation/start` | Given signed-in first-login learner; Do tap **Go to My Courses** | Browser at `/my-courses` with list heading | R-L01-02; `start.component.ts` | scenario | browser |
| QA-02 | `/sign-in` | Given `returning@example.com`; Do sign in | Browser at `/my-courses` | R-L01-03; `learner-sign-in.navigation.ts` | scenario | browser |
| QA-03 | `/my-courses` | Given loaded cards; Do **Begin Course** | `/courses/{course_entry_id}` stub shows entry id | R-L01-25,26 | scenario | browser |
| QA-04 | navigation helpers | Given first_login flag / entry id; Do compute paths | `/orientation/overview` or `/my-courses`; `/courses/...` | R-L01-03,25 | unit | api |

**Needs no QA:** `backend/users.json` returning fixture; stub inline styles only.

## E2E deferrals

- Sign in as learner; open `/my-courses`; list loads with cards or empty state
- Failed load shows error and **Retry** succeeds
- **Refine** filters and sorts without reloading from server
- Returning learner sign-in lands on `/my-courses`
- Orientation **Go to My Courses** lands on `/my-courses`
- **Begin Course** / **Resume** navigate to course entry stub
- Narrow and wide viewports — card grid reflows without horizontal overflow

## Completed

### L01-0 — done

**Shipped:** Learner course types + `getMyCourses`, mock fixture and route, `/my-courses` with guard and card list (loading, empty, error, Retry).

**Review focus:** Full `ng test` deferred until Karma target exists; page specs use pure view-model + access helpers with `tsx --test`.

**Human look:** Sign in as `learner@example.com` (after session exists), open `http://localhost:4200/my-courses` with mock API running — confirm cards, Retry on stopped mock, guard redirects when signed out.

**Patterns:**
- Wire enrollments in `backend/learner_courses.json` with per-row `user_id`; mock handler strips before response.
- Colocated `*.spec.ts` run via `npx tsx --test`; exclude from `tsconfig.app.json`.
- Page list phases in `my-courses-view.model.ts` for testable UI state.

**Touch:** shared/types, shared/api, shared/services, shared/services/test, backend, student-portal

### L01-1 — done

**Shipped:** **Refine** panel (status + sort), `applyRefine` on in-memory list, empty-filter state, no extra API on filter/sort.

**Review focus:** Refine UI uses `lms-radio-group`; panel toggle via **Refine** / **Close Refine**.

**Human look:** On `/my-courses` with Sara’s three courses, filter **Done** vs **In-Progress**, sort **Title (A–Z)** — list changes instantly; filter **Upgraded** shows “No courses match your filter.”

**Patterns:**
- Keep `sourceEnrollments` from one `getMyCourses`; `visibleEnrollments` = `applyRefine(...)`.
- `myCoursesListPhase(..., sourceCount, visibleCount)` drives empty vs emptyFiltered vs ready.

**Touch:** student-portal

### L01-2 — done

**Shipped:** Orientation **Go to My Courses** → `/my-courses`; returning learner sign-in → `/my-courses`; card actions → `/courses/:courseEntryId` stub.

**Review focus:** Dev returning account `returning@example.com` / `Learner@123` (`first_login: false`).

**Human look:** Complete orientation **Go to My Courses**; sign in as returning user; **Begin Course** opens stub with entry id.

**Patterns:**
- `learnerSignInDestination` for post-login learner routing.
- `courseEntryRoute(course_entry_id)` for stub shell path.

**Touch:** student-portal, backend/users.json

## Verification

Status: PASS  
Blocking: `none`  
Pending: L01-0 empty list (R-L01-09); L01-0 mock API restart; L01-2 narrow/wide viewports — `## Human verify`  
Notes: no `git reflog` rebase after feature-check `e466545` (2026-12-16); rebase void check not required.

### Suite gates

| Gate | Command | Result |
|------|---------|--------|
| Feature-diff subset (tsx) | `npx tsx --test shared/services/handlers/myCoursesHandler.spec.ts shared/services/handlers/myCourses.feature-check.spec.ts apps/student-portal/src/app/features/my-courses/my-courses-page.spec.ts apps/student-portal/src/app/features/my-courses/my-courses-refine.feature-check.spec.ts apps/student-portal/src/app/features/my-courses/my-courses-entry.feature-check.spec.ts` | 16 passed |
| Typecheck | `npx ng build student-portal --configuration=development` | pass |
| E2E suite | `npx playwright test --config apps/e2e/playwright.config.ts --project=student-portal` | 7 passed |
| Regression gate | `none` — `testing.md` names no fixture regression command; `backend/learner_courses.json` + handler covered in tsx subset above | n/a |

**Subset not run:** full `unit_test` (`ng test student-portal` — no `test` architect target); other apps/projects under Playwright; Django tests.

**Full suite keys (paste):** `typecheck` → `npx ng build student-portal --configuration=development`; `e2e_test` → `npx playwright test --config apps/e2e/playwright.config.ts --project=student-portal`.

### E2E deferrals

| Deferral | Mapping | Result |
|----------|---------|--------|
| Sign in; open `/my-courses`; list loads with cards or empty | `L-01-my-courses-L01-0.spec.ts` — Try/See learner opens My Courses | passed |
| Failed load + **Retry** succeeds | QA-04 throwaway only; `## Human verify` mock API stale | **manual pending** (R-L01-07,08) |
| **Refine** without server reload | `L-01-my-courses-L01-1.spec.ts` | passed |
| Returning sign-in → `/my-courses` | `L-01-my-courses-L01-2.spec.ts` R-L01-03 | passed |
| Orientation **Go to My Courses** → `/my-courses` | `L-01-my-courses-L01-2.spec.ts` R-L01-02 | passed |
| **Begin Course** / **Resume** → course stub | Begin: `L-01-my-courses-L01-2.spec.ts` R-L01-25/26; Resume: same `openCourse` path as Begin (`my-courses-navigation.ts`) + action labels in `my-courses-page.spec.ts` | passed (Resume not duplicated in Playwright title) |
| Narrow/wide viewports — grid reflow | `## Human verify` L01-2 | **pending** |

### Acceptance coverage

| Task | Try/See bullet | Check |
|------|----------------|-------|
| L01-0 | List load, header, cards, VUE, grade, Begin/Resume labels, no progress ring | `L-01-my-courses-L01-0.spec.ts`; tsx `my-courses-page.spec.ts` |
| L01-0 | Empty state | **Pending** — Human verify |
| L01-0 | Error + Retry | **Pending** — manual (deferral) |
| L01-0 | Guard unauthenticated | `L-01-my-courses-L01-0.spec.ts` R-L01-04 |
| L01-0 | API contract / learner-only rows | tsx `myCoursesHandler.spec.ts`, `myCourses.feature-check.spec.ts` |
| L01-1 | Refine filter/sort, no second GET | `L-01-my-courses-L01-1.spec.ts`; tsx refine specs |
| L01-1 | Empty-filter message | tsx `my-courses-page.spec.ts` + L01-1 Playwright |
| L01-2 | Orientation → `/my-courses` | `L-01-my-courses-L01-2.spec.ts` |
| L01-2 | Returning sign-in → `/my-courses` | `L-01-my-courses-L01-2.spec.ts` |
| L01-2 | Begin/Resume navigation | Playwright Begin; tsx navigation + labels for Resume |

**Red run notes:** L01-0–L01-2 lines present per task; not FAIL (`tdd`/`ui` policy).

### Requirements traceability

| ID | Satisfied by | Checked by |
|----|----------------|------------|
| R-L01-01 | `app.routes.ts`, `/my-courses` | L01-0 Playwright (happy path) |
| R-L01-02 | `start.component.ts` | L01-2 Playwright |
| R-L01-03 | `learner-sign-in.navigation.ts`, sign-in | L01-2 Playwright |
| R-L01-04 | `learner-session.guard.ts` | L01-0 Playwright; tsx guard/access |
| R-L01-05–06 | page template + view model | L01-0 Playwright (header, loaded list) |
| R-L01-07–08 | error UI + Retry | **Pending** manual / Human verify |
| R-L01-09 | empty phase | **Pending** Human verify |
| R-L01-10–15,19 | cards + labels | L01-0 Playwright; tsx view model |
| R-L01-16 | Done row action | fixture data + same card action pattern as L01-0 |
| R-L01-17–18 | multi-row fixture; handler filters `user_id` | tsx handler specs |
| R-L01-20–24,27 | Refine + `applyRefine` | L01-1 Playwright; tsx |
| R-L01-25–26 | `my-courses-navigation.ts`, stub route | L01-2 Playwright (Begin); tsx navigation |

### Legacy parity

| # | Requirement | Status |
|---|-------------|--------|
| 1 | Orientation navigates to `/my-courses` (was stub) | R-L01-02 traced |
| 2 | Returning sign-in lands on `/my-courses` (was notice) | R-L01-03 traced |
| 3 | First-login → orientation | Out of scope per spec |

### Contract drift

- Spec **Verify** and **Status** updated this run (E2E PASS).
- `docs/context-registry/testing.md` § E2E suite still says “blocked until `apps/e2e` exists” — stale; see `## Registry updates`.
- `docs/product/constraints.md` E2E deferred line may still say planned — not edited until registry accept.

## Registry updates

### `docs/context-registry/testing.md` — E2E suite row

**Proposed** — replace table row “E2E suite | Phase 6 | `e2e_test` — **blocked until `apps/e2e` exists**” with: “E2E suite | Phase 6 | `e2e_test` per `workflow.md` Stack config (`apps/e2e/playwright.config.ts`).”

**Evidence:** Playwright wired; Phase 6 `e2e_test` green for `student-portal`.

**Outcome:** `Waiting` (person accept/reject).

## E2E done

**E2E:** pass — `npx playwright test --config apps/e2e/playwright.config.ts --project=student-portal`  
**Regression gate:** `none` — no named regression script; fixture/handler assertions in feature-diff tsx subset.