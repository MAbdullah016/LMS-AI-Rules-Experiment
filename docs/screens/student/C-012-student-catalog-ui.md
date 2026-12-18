# Student-portal catalog UI

## Metadata

| Field | Value |
|-------|--------|
| Screen id | C-012-student-catalog-ui |
| Ref | C-012 |
| Name | Student-portal catalog UI |
| App | `student-portal` |
| Route(s) | `/courses`; detail `/courses/:courseId` |
| Roles | Guest; signed-in non-admin users read-only |
| Type | Catalog / list + detail |
| Status | shipped |
| Functional spec | `docs/specifications/course-catalog.md` § Course catalog |

## Split

Status: Created

Split from: C-01 — `docs/screens/student/C-01-course-catalog.md`

Order: 2 of 2; after C-011

States: Loading, Ready, Empty, Error, DetailLoading, DetailReady, DetailError, DetailNotFound

## Requirements

### Opening the catalog

Guests can open a dedicated catalog route without signing in; the default app entry route stays unchanged in this feature.

**R-C01-01**. The catalog list surface SHALL be available at route `/courses` without requiring sign-in.

**R-C01-02**. The catalog detail surface SHALL be available at route `/courses/:courseId` without requiring sign-in, where `:courseId` is the stable course identifier returned by the published catalog API.

**R-C01-03**. The student portal SHALL NOT require an authenticated session to read the catalog list or detail in Ready, Empty, Loading, DetailLoading, DetailReady, DetailError, or DetailNotFound.

### Catalog list

Visitors see published certification tracks as cards with the same headline fields used on My Courses cards (title, vendor, exam id when present, passing-rule text).

**R-C01-04**. WHILE Loading is active on `/courses`, the page SHALL show a loading indicator and SHALL NOT show course cards as if loaded.

**R-C01-05**. WHEN the published catalog fetch succeeds with at least one course, the page SHALL show a **Course catalog** heading and one card per published course.

**R-C01-06**. Each catalog card SHALL show the course title as the primary label.

**R-C01-07**. Each catalog card SHALL show the vendor name.

**R-C01-08**. WHEN the course has a VUE or exam number, the card SHALL show that identifier.

**R-C01-09**. Each catalog card SHALL show the passing grade label as user-visible text (certification passing rule).

**R-C01-10**. WHEN the published catalog fetch succeeds with zero courses, the page SHALL show an empty-catalog message and SHALL NOT show course cards.

**R-C01-11**. WHEN Error is active on the list, the page SHALL show a clear message that the catalog could not be loaded.

**R-C01-12**. WHEN Error is shown on the list, the page SHALL offer **Retry** and WHEN the guest activates **Retry**, the app SHALL attempt the published catalog fetch again.

**R-C01-13**. The list SHALL order visible cards by the course **sort order** from the API (ascending), then by title when sort order ties.

**R-C01-14**. WHEN the guest activates **View** on a card, the app SHALL navigate to `/courses/:courseId` for that card’s course.

**R-C01-15**. The catalog list SHALL NOT show draft or archived courses.

### Course detail

Guests open one course for full marketing fields before applying.

**R-C01-16**. WHILE DetailLoading is active, the detail page SHALL show a loading indicator and SHALL NOT show full course content as if loaded.

**R-C01-17**. WHEN DetailReady is active, the page SHALL show the course title, vendor name, description when present, VUE or exam number when present, and passing grade label.

**R-C01-18**. WHEN DetailError is active, the page SHALL show a clear message that the course could not be loaded and SHALL offer **Retry**.

**R-C01-19**. WHEN DetailNotFound is active, the page SHALL show that the course is not available and SHALL NOT show draft or archived content.

**R-C01-20**. WHEN the guest activates **Apply** on the detail page, the app SHALL navigate toward application registration carrying the selected course identifier as query parameter `course_id` equal to `:courseId`.

Example: guest on `/courses/42` taps **Apply** → browser shows `/apply/register?course_id=42` (register screen may ignore the parameter until a later apply spec).

**R-C01-21**. WHEN the guest activates **Apply** on a list card, the app SHALL navigate toward application registration with the same `course_id` query parameter for that card’s course.

## Summary

This gate ships the **guest** course catalog in `student-portal`: list at `/courses` and detail at `/courses/:courseId`, both without sign-in. Cards reuse the same headline fields as **My Courses** (title, vendor, VUE when present, passing grade label) but show **published catalog** rows from **C-011** `GET /api/v1/catalog/courses/`, not enrollments. Loading, empty, error, and detail states (including not available) are distinct routes with retry on list and detail faults. **View** opens detail; **Apply** (list or detail) navigates to `/apply/register?course_id=` with the catalog id. The default `'' → apply/register` entry redirect stays unchanged. L-01 **Begin/Resume** moves off `courses/:courseEntryId` to `course-entry/:courseEntryId` so public catalog ids own `/courses/:courseId`.

**Order:** Build order **4** in `docs/screens/INDEX.md`; tasks file `docs/tasks/student/C012-tasks.md` (at `/run-decompose`).

## Layout

Guest catalog pages use the existing student-portal chrome (header / layout patterns in `ui.txt`); no new shell type required for MVP.

### Loading

```
[ Header ]
[ Course catalog heading ]
[ spinner / skeleton — no cards ]
```
R-C01-04, R-C01-05

### Ready

```
[ Header ]
[ Course catalog heading ]
+----------+  +----------+
| title    |  | title    |
| vendor   |  | vendor   |
| VUE #?   |  | ...      |
| grade rule| | grade    |
| [View] [Apply]
+----------+  +----------+
```
R-C01-05–R-C01-09, R-C01-13–R-C01-15, R-C01-21

### Empty

```
[ Header ]
[ Course catalog heading ]
[ empty-catalog message — no cards ]
```
R-C01-10

### Error

```
[ Header ]
[ Course catalog heading ]
[ error — catalog could not be loaded ]
[ Retry ]
```
R-C01-11, R-C01-12

### DetailLoading

```
[ Header ]
[ back / catalog link ]
[ spinner — no full detail body ]
```
R-C01-16

### DetailReady

```
[ Header ]
[ link back to /courses ]
[ title ]
[ vendor ]
[ description? ]
[ VUE / exam #? ]
[ passing grade label ]
[ Apply ]
```
R-C01-17, R-C01-20

### DetailError

```
[ Header ]
[ error — course could not be loaded ]
[ Retry ]
```
R-C01-18

### DetailNotFound

```
[ Header ]
[ course not available message — no draft/archived body ]
[ link back to /courses ]
```
R-C01-19

Focus order: header first, then page heading, then cards or detail actions top-to-bottom (R-C01-05, R-C01-14).

## Code shape

Legend: **★** new · **+** changed · **◇** call without change

~~~
┌ package shared-types ──────────────────────────────────────────────┐
│ ┌ CatalogCourse · CatalogCourseStatus ◇ ─────────────────────────┐ │
│ └────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────┬───────────────────────────────────┘
                               │
┌ package shared/api ◇ ────────┴─────────────────────────────────────┐
│ CatalogCoursesPageResponse · CatalogCourseDetailResponse            │
└──────────────────────────────┬─────────────────────────────────────┘
                               ▼
┌ package shared/services ★ ───────────────────────────────────────────┐
│ ┌ API_URL.CATALOG ★ ────────────────────────────────────────────────┐ │
│ │ GET collection · GET by :courseId                                  │ │
│ └───────────────────────────────┬───────────────────────────────────┘ │
│ ┌ catalogCoursesHandler ★ ──────┴──────────────────────────────────┐ │
│ │ getCatalogCoursesPage() · getCatalogCourseById(courseId)           │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│ httpClient ◇ · toEnvelope ◇ · authInterceptor ◇ (no token required)  │
│ mock: catalogCourses.handlers ★ → published-only fixture rows         │
└──────────────────────────────┬───────────────────────────────────────┘
                               ▲
┌ package student-portal ★ ──────┴─────────────────────────────────────┐
│ ┌ catalog-list-page ★ ───────────────────────────────────────────────┐ │
│ │ route `/courses` · states Loading/Ready/Empty/Error               │ │
│ └───────────────────────────────┬────────────────────────────────────┘ │
│ ┌ catalog-detail-page ★ ─────────┴──────────────────────────────────┐ │
│ │ route `/courses/:courseId` · DetailLoading/Ready/Error/NotFound    │ │
│ └───────────────────────────────┬────────────────────────────────────┘ │
│ ┌ catalog-navigation ★ ───────────┴──────────────────────────────────┐ │
│ │ catalogDetailRoute · applyRegisterRoute(course_id query)           │ │
│ └────────────────────────────────────────────────────────────────────┘ │
│ app.routes + — `/courses` list before `:courseId` detail             │
│ my-courses-navigation + — courseEntryRoute → `/course-entry/...`       │
│ app.routes + — learner stub `course-entry/:courseEntryId`              │
│ course-entry-stub ◇ (path param rename only)                             │
└────────────────────────────────────────────────────────────────────────┘
~~~

**What this locks:** guest routes `/courses` and `/courses/:courseId`; handler URLs aligned with **C-011**; card fields and ordering (API sort_order then title tie-break on client if needed); Apply handoff `course_id`; learner entry relocation off `/courses/:courseEntryId`.

**What stays free:** card CSS split, detail layout columns, exact empty/error copy, mock JSON filename.

Verify: **none yet** — depends on **C-011** handler wiring and pages.

Not called from this surface: admin catalog APIs; enrollments `getMyCourses`; applicant mutations except navigation to register.

## Navigation

| From | Action | To |
|------|--------|-----|
| Any | Open `/courses` | List (no guard) |
| List **View** | activate | `/courses/:courseId` |
| List **Apply** | activate | `/apply/register?course_id=:courseId` |
| Detail **Apply** | activate | `/apply/register?course_id=:courseId` |
| Detail not found / back | activate | `/courses` |
| L-01 card Begin/Resume | activate | `/course-entry/:courseEntryId` (relocated stub) |

Default app entry `'' → apply/register` unchanged (R-C01-01 scope: catalog exists, not default landing).

## Mock data

Dev / mock API serves the same paths as Django **C-011**:

- `GET /api/v1/catalog/courses/` — paginated `CatalogCoursesPageResponse` with **published** rows only (ids stable for walkthroughs).
- `GET /api/v1/catalog/courses/:id/` — `CatalogCourseDetailResponse` or not-available envelope for unknown/draft/archived ids.

Fixture: extend repo-root `backend/*.json` or handler inline seed — document published ids used in manual QA (align with `docs/WALKTHROUGH.md` when ids are added).

## API contracts

Consumer only — wire types owned by **C-011** (`shared/types/course/catalog-course.types.ts`, `shared/api/response-models/catalog-courses.response.ts`).

| Client call | HTTP (provider) | Response |
|-------------|-----------------|----------|
| `getCatalogCoursesPage(limit?, offset?)` | `GET /api/v1/catalog/courses/` | `CatalogCoursesPageResponse` |
| `getCatalogCourseById(courseId)` | `GET /api/v1/catalog/courses/:courseId/` | `CatalogCourseDetailResponse` |

List ordering: trust API **published** sort (R-C01-13, R-C01-22); client may secondary-sort by title when `sort_order` ties.

Detail not available: map provider error to **DetailNotFound** (R-C01-19, R-C01-24).

**Checked:** `catalogCoursesHandler.ts` + mock `catalogCourses.handlers.ts`; list + detail pages at `/courses` and `/courses/:courseId`; learner stub on `/course-entry/:courseEntryId`. Builder specs: 11 tsx tests across handler + list + detail view models.