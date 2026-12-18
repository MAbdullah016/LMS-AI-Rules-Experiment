# Course catalog

## Metadata

| Field | Value |
|-------|--------|
| Screen id | C-01-course-catalog |
| Ref | C-01 |
| Name | Course catalog |
| App | `student-portal` (browse UI); published data from `apps/backend` **courses** module |
| Route(s) | `/courses`; detail `/courses/:courseId` |
| Roles | Guest; signed-in non-admin users read-only |
| Type | Catalog / list + detail |
| Status | requirements |
| Functional spec | `docs/specifications/course-catalog.md` § Course catalog |

## Context

Spoken checklist (Phase 0 ingest — SSH Pearson Skilling Suite):

| Question | Answer |
|----------|--------|
| Design files or design-canvas directory? | `ui.txt` (repo root). Marketing reference: [skillsharehub.com/pearson-vue/courses/](https://skillsharehub.com/pearson-vue/courses/). |
| Running / live reference? | Skills Share Hub Pearson marketing site (catalog + enroll funnel); product LMS not deployed yet. |
| Current server / environment URL(s)? | Local: `npm run student:dev` → `http://localhost:4200`; mock API `http://localhost:3000`; Django `apps/backend` when wired. |
| Related tickets or docs? | `docs/specifications/course-catalog.md`, `docs/product/constraints.md`; course-linked apply with `course_id` (out of scope here). |
| Replace, port, or extend existing screen? | **New** public catalog. Today `student-portal` default is `/apply/register` with **segment** on register — not course pick. No in-app catalog yet. |
| Anything else? | Backend-first acceptable for MVP (API before Angular); **Apply** may navigate to register with `course_id` in a later apply spec. |

## Legacy behaviour

| # | Area | Legacy does | Evidence |
|---|------|-------------|----------|
| 1 | App entry | Redirect to `/apply/register` | `apps/student-portal/src/app/app.routes.ts:8`, `app.routes.ts:118` |
| 2 | Register form | **Segment** (demographic), not course catalog | `shared/utils/constants/applicant-options.ts:24` (`SEGMENTS`) |
| 3 | My Courses L-01 | **Enrolled** learner list post-sign-in — not public catalog | `docs/screens/student/L-01-my-courses.md` |
| 4 | Course entry stub | Learner-only `courses/:courseEntryId` (guarded), not a public catalog detail | `apps/student-portal/src/app/app.routes.ts:112-115` |

Covered: 4 → route collision resolved in Open Questions (learner entry moves at C-01 implement)  
Out of scope: 1, 2, 3

## States

| # | State | Entered when | Leaves to | Who or what triggers it |
|---|--------|--------------|-----------|-------------------------|
| 1 | Loading | Guest opens `/courses` and the published catalog fetch starts | Ready, Empty, or Error | Route activation |
| 2 | Ready | Catalog fetch succeeds with at least one published course | DetailLoading, Loading, Error | Successful list response |
| 3 | Empty | Catalog fetch succeeds with zero published courses | Loading, Error | Successful empty list |
| 4 | Error | Catalog list fetch fails | Loading | Failed list response; guest activates **Retry** when shown |
| 5 | DetailLoading | Guest opens `/courses/:courseId` and the course detail fetch starts | DetailReady, DetailError, or DetailNotFound | Navigation to a course |
| 6 | DetailReady | Detail fetch succeeds for a published course | Ready, DetailLoading | Successful detail response; guest returns to list |
| 7 | DetailError | Detail fetch fails for a network or server fault | DetailLoading | Failed detail response; guest activates **Retry** when shown |
| 8 | DetailNotFound | Detail fetch succeeds with an outcome that the course is not available on the public catalog | Ready | Unpublished, archived, or unknown id for public read |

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

### Public published catalog API (read)

Anonymous clients receive only published courses; retired and draft catalog rows stay hidden from public read.

**R-C01-22**. WHEN an anonymous client requests the published courses collection, the courses module SHALL return only courses whose status is **published**, ordered by **sort order** ascending.

**R-C01-23**. WHEN an anonymous client requests a single course by id and that course is **published**, the courses module SHALL return that course’s catalog fields (title, vendor name, VUE or exam number, passing grade label, description, sort order, status, and stable id).

**R-C01-24**. WHEN an anonymous client requests a single course by id and the course is **draft** or **archived**, the courses module SHALL NOT return catalog content and SHALL indicate the course is not available to the public reader.

**R-C01-25**. The public catalog API SHALL NOT accept create, update, archive, or hard-delete mutations from anonymous or learner callers.

**R-C01-26**. The public catalog API SHALL NOT enroll a user or create an account.

## Open Questions

- Route name `/courses` for the public catalog (distinct from learner **My Courses** at `/my-courses`).
  Recommended: keep `/courses` for the marketing catalog — matches build order doc and SSH funnel wording.
  **Answered:** `/courses` and `/courses/:courseId` for MVP; slug remains optional data only until a later URL spec.

- Vendor filter on API vs client-only for MVP.
  Recommended: client-only filter on C-01 if added later; public API returns the full published list sorted — simpler contract for backend-first delivery.
  **Answered:** client-only for MVP; no required vendor query parameter on the public collection.

- Pathway / track tier (Foundational, Expert) as a catalog field.
  Recommended: defer; use `sort_order` and vendor name only for MVP — matches functional spec open question.
  **Answered:** no pathway tier field in MVP catalog.

- Apply register screen consuming `course_id`.
  Recommended: C-01 only passes `course_id` on navigation; register behaviour is a downstream spec.
  **Answered:** handoff query param `course_id` only; no register API change in this feature.

- Public catalog detail vs learner **course entry** route both use `courses/:id` shape today (stub on `courses/:courseEntryId`).
  Recommended: public marketing owns `/courses` (list) and `/courses/:courseId` (detail); relocate L-01 **Begin/Resume** stub off that path (e.g. `/course-entry/:courseEntryId`) when C-01 routes ship.
  **Answered:** implement C-01 with `/courses` + `/courses/:courseId`; change learner stub path in the same student-portal routing pass so only one parameterized `courses/*` child exists.

## Split

Status: Created

Split into: C-011, C-012

## Pieces

| # | Ref | Spec | Title | Requirements | States | After | Why separable |
|---|-----|------|-------|--------------|--------|-------|---------------|
| 1 | C-011 | `docs/screens/student/C-011-published-catalog-api.md` | Ship published catalog read API | R-C01-22, R-C01-23, R-C01-24, R-C01-25, R-C01-26 | None | — | Anonymous GET list/detail verifiable with unit/API tests; default branch works without student-portal routes |
| 2 | C-012 | `docs/screens/student/C-012-student-catalog-ui.md` | Ship student-portal catalog UI | R-C01-01, R-C01-02, R-C01-03, R-C01-04, R-C01-05, R-C01-06, R-C01-07, R-C01-08, R-C01-09, R-C01-10, R-C01-11, R-C01-12, R-C01-13, R-C01-14, R-C01-15, R-C01-16, R-C01-17, R-C01-18, R-C01-19, R-C01-20, R-C01-21 | Loading, Ready, Empty, Error, DetailLoading, DetailReady, DetailError, DetailNotFound | 1 (needs published catalog API) | Guest routes and cards need no admin write paths; hidden until piece 2 merges if API already on main |

## Coverage

| Parent requirement | Piece |
|---|---|
| R-C01-01 | 2 |
| R-C01-02 | 2 |
| R-C01-03 | 2 |
| R-C01-04 | 2 |
| R-C01-05 | 2 |
| R-C01-06 | 2 |
| R-C01-07 | 2 |
| R-C01-08 | 2 |
| R-C01-09 | 2 |
| R-C01-10 | 2 |
| R-C01-11 | 2 |
| R-C01-12 | 2 |
| R-C01-13 | 2 |
| R-C01-14 | 2 |
| R-C01-15 | 2 |
| R-C01-16 | 2 |
| R-C01-17 | 2 |
| R-C01-18 | 2 |
| R-C01-19 | 2 |
| R-C01-20 | 2 |
| R-C01-21 | 2 |
| R-C01-22 | 1 |
| R-C01-23 | 1 |
| R-C01-24 | 1 |
| R-C01-25 | 1 |
| R-C01-26 | 1 |

## Shared contracts

| Contract | Owner | Also used by |
|---|---|---|
| `CourseEntity` / course persistence (catalog fields, status) | 1 | 2 |
| Anonymous `GET` published courses collection | 1 | 2 |
| Anonymous `GET` published course by id | 1 | 2 |