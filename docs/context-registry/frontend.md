# Frontend

## Rules

- **Apps:** `apps/student-portal` (primary), `admin-portal`, `instructor-portal` — Angular 20, prefix `lms`.
- **Shared UI:** `shared/ui` — components, `tokens.css`, `base.css`; specs reference **`ui.txt`** (`.boton-elegante`, `.input`, stepper, radios).
- **Theme:** white background, black ink.
- **Routing:** guards enforce flow order; unauthenticated apply routes redirect to register.
- **Pages** do not import `httpClient` directly — handlers only.
- **Forms:** Angular validators in `shared/validation/angular`; rules/schemas for shared validation with API.
- **Presentation:** escape user content; keep business rules out of templates.

## In code

- **`/my-courses`** — `learnerSessionGuard`, `MyCoursesPageComponent`; header via `PortalHeaderComponent`; list states loading / empty / error+Retry / cards; client-side **Refine** (status filter + sort) over `sourceEnrollments` (L-01).
- **Learner entry** — orientation start → `/my-courses`; `learnerSignInDestination` (returning → `/my-courses`); `/courses/:courseEntryId` stub guarded like My Courses.