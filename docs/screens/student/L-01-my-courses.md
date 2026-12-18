# My Courses

## Metadata

| Field | Value |
|-------|--------|
| Screen id | L-01-my-courses |
| App | `student-portal` |
| Route(s) | `/my-courses` |
| Roles | Learner |
| Type | Dashboard / list |
| Status | shipped |
| Ref | L-01 |
| Functional spec | `docs/specifications/specifications.md` § Learner – My Courses; MVP FSD §4.1–4.2 |

## Context

Spoken checklist (from Phase 0 draft):

| Question | Answer |
|----------|--------|
| Design files or design-canvas directory? | `ui.txt` (repo root) for UI patterns. No separate Figma/canvas in repo. |
| Running / live reference? | None — no deployed Pearson instance referenced in repo. |
| Current server / environment URL(s)? | Local: `npm run student:dev` → `http://localhost:4200`; mock API `http://localhost:3000`. |
| Related tickets or docs? | `docs/specifications/specifications.md`, `docs/WALKTHROUGH.md`, `docs/product/constraints.md`; MVP Functional Specification PDF (proposal). |
| Replace, port, or extend existing screen? | **Extend** learner journey after sign-in/orientation. **Replaces stub** on `/orientation/start` and post-sign-in notice for returning learners. Apply/orientation flows unchanged. |
| Anything else? | None |

## Legacy behaviour

| # | Area | Legacy does | Evidence |
|---|------|-------------|----------|
| 1 | Orientation Start — Go to My Courses | Completes orientation step locally; shows “My Courses is not built yet”; no navigation to a courses route | `apps/student-portal/src/app/features/orientation/start/start.component.ts:30-33`, `start.component.html:22-25` |
| 2 | Sign-in — returning learner | Success notice: “Signed in. My Courses is not built yet.”; stays on sign-in | `apps/student-portal/src/app/features/auth/sign-in/sign-in.component.ts:61-62` |
| 3 | Sign-in — first login learner | Redirects to `/orientation/overview` (unchanged) | `sign-in.component.ts:59-60` |

Covered: 1 → R-L01-01, R-L01-02; 2 → R-L01-03  
Out of scope: 3

## States

| # | State | Entered when | Leaves to | Who or what triggers it |
|---|--------|--------------|-----------|-------------------------|
| 1 | BlockedUnauthenticated | Learner opens `/my-courses` with no valid session | Sign-in route | Auth guard / missing user in token store |
| 2 | Loading | Authenticated learner lands on `/my-courses` and enrollments fetch starts | Ready, Empty, or Error | Route activation |
| 3 | Ready | Enrollments fetch succeeds with at least one row matching current filter | RefineOpen, EmptyFiltered, Loading (retry), Error | Successful list response |
| 4 | Empty | Enrollments fetch succeeds with zero enrollments for the learner | Loading (retry), Ready | Successful empty list |
| 5 | EmptyFiltered | Ready but Refine filters exclude every card | Ready | Learner changes Refine |
| 6 | Error | Enrollments fetch fails | Loading | Failed list response; learner taps Retry when shown |
| 7 | RefineOpen | Learner opens Refine while in Ready or EmptyFiltered | Ready or EmptyFiltered | Learner opens or closes Refine |

## Summary

Signed-in learners open **My Courses** at `/my-courses` to see a card list of their enrollments, optionally narrow it with **Refine** (client-side filter and sort), and start or continue a course from each card. The page loads enrollments once through the shared handler/envelope pattern; Refine does not call the server again. Loading, empty, filter-empty, and error states are distinct on the same route. Orientation **Go to My Courses** and returning-learner sign-in navigate here. Opening a course leaves this app area for a downstream course shell (not designed here). The header, JWT session, and `tokenStore` behave like the rest of student-portal.

**Order:** Build order **1** in `docs/screens/INDEX.md`; tasks file `docs/tasks/student/L01-tasks.md` (created at `/run-decompose`).

## Layout

**BlockedUnauthenticated** — no frame; immediate redirect to sign-in (R-L01-04).

### Loading

```
[ Header ]
[ My Courses heading ]
[ spinner / skeleton — no cards ]
```
R-L01-05, R-L01-06

### Empty

```
[ Header ]
[ My Courses heading ]     [ Refine ]
[ empty message — no enrollments ]
```
R-L01-05, R-L01-09, R-L01-20

### Error

```
[ Header ]
[ My Courses heading ]
[ error message — could not load courses ]
[ Retry ]
```
R-L01-05, R-L01-07, R-L01-08

### Ready

```
[ Header ]
[ My Courses heading ]     [ Refine ]
+----------+  +----------+
| title    |  | title    |
| VUE #    |  | ...      |
| grade rule|
| [Begin/Resume]
+----------+  +----------+
```
R-L01-05, R-L01-10–R-L01-19, R-L01-25–R-L01-26

### EmptyFiltered

Same as **Ready** but card area shows empty-filter message only (no unrelated cards).  
R-L01-24

### RefineOpen

**Ready** or **EmptyFiltered** layout with Refine panel open: status filter choices (In-Progress, Not Started, Done, Not Enrolled, Upgraded) and sort (Last enrolled, Title A–Z).  
R-L01-20–R-L01-23

Focus order: header menus first (existing portal pattern), then **My Courses** heading, **Refine**, then course cards top-to-bottom, left-to-right (R-L01-05, R-L01-10, R-L01-20).

## Code shape

Legend: ★ new; + changed; ◇ called, unchanged.

```
┌ package @lms/types ──────────────────────────────────────────────┐
│ ┌ LearnerCourseStatus ★ ──────────────────────────────────────┐   │
│ │ not_started | in_progress | done | not_enrolled | upgraded   │   │
│ └────────────────────────────────────────────────────────────┘   │
│ ┌ LearnerCourseEnrollment ★ ─────────────────────────────────┐   │
│ │ enrollment_id, course_id, title, vue_exam_number?,         │   │
│ │ passing_grade_label, status, last_enrolled_at, vendor_name? │   │
│ │ course_entry_id (for navigation to shell)                    │   │
│ └────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
              │
              ▼
┌ package @lms/api ──────────────────────────────────────────────────┐
│ ┌ MyCoursesListResponse ★ ─────────────────────────────────────┐ │
│ │ enrollments: LearnerCourseEnrollment[]                         │ │
│ └────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────┘
              │
              ▼
┌ package @lms/services ─────────────────────────────────────────────┐
│ api_url: LEARNERS.MY_COURSES ★                                       │
│ ┌ myCoursesHandler ★ ──────────────────────────────────────────────┐ │
│ │ getMyCourses() → Envelope<MyCoursesListResponse>                 │ │
│ └────────────────────────────────────────────────────────────────┘ │
│ tokenStore ◇   httpClient ◇   authInterceptor ◇                      │
└──────────────────────────────────────────────────────────────────────┘
              ▲
              │ getMyCourses()
┌ package student-portal ────────────────────────────────────────────┐
│ my-courses route and learnerSessionGuard ★                           │
│ my-courses surface ◇+ enrollments list, Refine state, course cards    │
│ sign-in flow ◇+ returning learner navigates to my-courses             │
│ orientation start ◇+ Go to My Courses navigates to my-courses         │
└──────────────────────────────────────────────────────────────────────┘
```

**What this locks:** types above, `getMyCourses`, route `/my-courses`, guard behavior, navigation targets for R-L01-02, R-L01-03, R-L01-25, R-L01-26.

**What stays free:** card markup split, Refine as panel vs drawer, private component names.

Verify: PASS — `docs/tasks/student/L01-tasks.md` § Verification, § E2E done (2026-12-16)

**Not called from this surface:** applicant-only endpoints; enrolment POST; assessment APIs.

## Requirements

### Access and entry

The signed-in learner can open My Courses from orientation or after return sign-in, and only their own enrollments appear.

**R-L01-01**. The surface SHALL be available at route `/my-courses` for an authenticated user whose role is Learner.

**R-L01-02**. WHEN the learner completes orientation on **Go to My Courses**, the app SHALL navigate to `/my-courses`.

Example: learner on `/orientation/start` taps **Go to My Courses** → browser shows `/my-courses`.

**R-L01-03**. WHEN a returning learner signs in successfully and is not required to complete orientation first, the app SHALL navigate to `/my-courses`.

**R-L01-04**. WHEN a user without a valid learner session opens `/my-courses`, the app SHALL NOT show the course list and SHALL redirect to sign-in.

**R-L01-05**. The page SHALL show the existing student portal header with the learner name, help menu, and sign out.

### Loading and errors

The learner always sees whether the list is loading, empty, failed, or ready.

**R-L01-06**. WHILE the enrollments fetch is in progress, the page SHALL show a loading indicator and SHALL NOT show course cards as if loaded.

**R-L01-07**. WHEN the enrollments fetch fails, the page SHALL show a clear error message that the courses could not be loaded.

**R-L01-08**. WHEN the error state is shown, the page SHALL offer **Retry** and WHEN the learner activates **Retry**, the app SHALL attempt the enrollments fetch again.

**R-L01-09**. WHEN the enrollments fetch succeeds and the learner has no enrollments, the page SHALL show an empty message and SHALL NOT show course cards.

### Course cards

Each enrollment appears as a card with title, exam id when applicable, passing-grade text, and the correct action.

**R-L01-10**. WHEN the enrollments fetch succeeds with at least one enrollment, the page SHALL show a **My Courses** heading and one card per enrollment.

**R-L01-11**. Each course card SHALL show the course title as the primary label.

**R-L01-12**. WHEN the enrollment includes an official exam or VUE identifier, the card SHALL show that identifier.

**R-L01-13**. Each course card SHALL show the certification passing rule as user-visible text (for example, grade required for a certificate).

**R-L01-14**. WHEN the enrollment status is Not Started, the card primary action label SHALL be **Begin Course**.

**R-L01-15**. WHEN the enrollment status is In-Progress, the card primary action label SHALL be **Resume** or **Resume Course**.

**R-L01-16**. WHEN the enrollment status is Done, the card SHALL appear in the list and SHALL offer a primary action that opens that course for the learner.

**R-L01-17**. The list SHALL include courses from different vendors or tracks without requiring the learner to switch portals.

**R-L01-18**. The page SHALL NOT show enrollments assigned to another user.

**R-L01-19**. The course card SHALL NOT show a percentage-complete ring or progress meter on this page in v1.

### Refine — filter and sort

The learner can narrow and order the list without changing enrollments on the server.

**R-L01-20**. The page SHALL provide a **Refine** control that opens filter and sort options.

**R-L01-21**. WHEN Refine is open, the learner SHALL be able to filter by each of: In-Progress, Not Started, Done, Not Enrolled, and Upgraded.

**R-L01-22**. WHEN Refine is open, the learner SHALL be able to sort by Last enrolled or by Title (A–Z).

**R-L01-23**. WHEN the learner applies a filter or sort, the visible cards SHALL update to match without requesting a new enrollment on the server.

**R-L01-24**. WHEN no card matches the active filter, the page SHALL show an empty-filter message and SHALL NOT show unrelated cards.

### Begin and resume

Card actions start or continue the correct course; the course interior is a separate screen.

**R-L01-25**. WHEN the learner activates **Begin Course** on a card, the app SHALL open that enrollment’s course entry (downstream course shell).

**R-L01-26**. WHEN the learner activates **Resume** or **Resume Course** on a card, the app SHALL open that enrollment’s course entry at the learner’s continue point (downstream course shell).

**R-L01-27**. The page SHALL NOT enroll the learner in a new course solely through Refine, filter, or sort controls.

## Open Questions

- None.

## Navigation

| From | How | Requirement |
|------|-----|-------------|
| `/orientation/start` | **Go to My Courses** | R-L01-02 |
| `/sign-in` | Successful login, learner not on first-orientation path | R-L01-03 |
| `/sign-in` | Unauthenticated visit to `/my-courses` (guard) | R-L01-04 |

| To | How | Requirement |
|----|-----|-------------|
| `/sign-in` | No session on `/my-courses` | R-L01-04 |
| Course shell (placeholder) | **Begin Course** / **Resume** — route TBD at decompose (e.g. `/courses/:courseEntryId`); stub OK until L-02+ spec | R-L01-25, R-L01-26 |

## Mock data

Fixture file: `backend/learner_courses.json` (new) — array of enrollments for dev learner accounts, snake_case fields matching `LearnerCourseEnrollment` wire shape. Mock handler module: `shared/services/test/handlers/learnerCourses.handlers.ts` (new). Example success body lives in that fixture; see API contracts.

## API contracts

### Types (wire: snake_case)

```ts
// shared/types/course/learner-course.types.ts (new)
type LearnerCourseStatus =
  | 'not_started'
  | 'in_progress'
  | 'done'
  | 'not_enrolled'
  | 'upgraded';

interface LearnerCourseEnrollment {
  enrollment_id: string;
  course_id: string;
  title: string;
  vue_exam_number: string | null;
  passing_grade_label: string;
  status: LearnerCourseStatus;
  last_enrolled_at: string; // ISO date
  vendor_name: string | null;
  course_entry_id: string;
}

// shared/api/response-models/my-courses.response.ts (new)
type MyCoursesListResponse = {
  enrollments: LearnerCourseEnrollment[];
};
```

No new error body beyond standard envelope error for this read.

### Provider HTTP

| Method | Path | Request | Response | Error |
|--------|------|---------|----------|-------|
| GET | `/api/v1/learners/me/courses/` | — | `MyCoursesListResponse` | envelope `status: error` |

**Checked:** no prior backend; consumer is `student-portal` via `myCoursesHandler` and mock test API (Django module may follow later).

## Split

Status: Not split

## Not split because

My Courses is one learner route (`/my-courses`) with a single enrollments read, one card list, client-side **Refine** on that list, and shared loading/empty/error states. Access wiring (orientation, sign-in) ships with the same surface. **Begin** / **Resume** only navigate outward; the course interior is a separate future screen, not a second piece of this spec. Splitting list vs Refine or vs entry would add design/build overhead without a separate pass/fail or merge boundary.