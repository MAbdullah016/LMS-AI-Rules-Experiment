# L-01 — My Courses (draft)

## Metadata

| Field | Value |
|-------|--------|
| Ref | L-01 |
| Name | My Courses |
| Role | Learner |
| Type | Dashboard / list |
| App | `student-portal` |
| Route | `/my-courses` (proposed — confirm in Phase 1) |
| Build order | 1 |
| Functional spec | `docs/specifications/specifications.md` § Learner – My Courses; MVP FSD §4.1–4.2, hub §3.1 / §3.4 |

## Context

Spoken checklist (Phase 0 ingest — recorded from repo + attached spec; correct in chat if wrong):

| Question | Answer |
|----------|--------|
| Design files or design-canvas directory? | `ui.txt` (repo root) for UI patterns. No separate Figma/canvas in repo. |
| Running / live reference? | None — no deployed Pearson instance referenced in repo. |
| Current server / environment URL(s)? | Local: `npm run student:dev` → `http://localhost:4200`; mock API `http://localhost:3000`. |
| Related tickets or docs? | `docs/specifications/specifications.md`, `docs/WALKTHROUGH.md`, `docs/product/constraints.md`; MVP Functional Specification PDF (proposal, user attachment). |
| Replace, port, or extend existing screen? | **Extend** learner journey after sign-in/orientation. **Replaces stub** on `/orientation/start` (“Go to My Courses” does not navigate) and post-sign-in notice for returning learners. Apply/orientation flows unchanged. |
| Anything else? | None |

## User goal

- See all assigned / enrolled certification courses in one hub.
- Filter by progress status and sort the list (Refine).
- Start a new course (**Begin Course**) or continue (**Resume**).
- Reach the correct course entry when tapping a card action (course interior is later).

## Layout

```
+------------------------------------------------------------------+
|  [Header: name, ?, Guest menu, Sign out]                         |
+------------------------------------------------------------------+
|  My Courses                              [ Refine v ]            |
|                                                                  |
|  +------------------------+  +------------------------+          |
|  | Course title           |  | Course title           |          |
|  | VUE # (if any)         |  | ...                    |          |
|  | Grade for cert: 80%    |  |                        |          |
|  | [ Begin Course ]       |  | [ Resume Course ]      |          |
|  +------------------------+  +------------------------+          |
|                                                                  |
|  (empty / loading / error states as needed)                      |
+------------------------------------------------------------------+
```

Refine panel (when open): status filters + sort options (see States).

## States

| State | When |
|-------|------|
| Loading | Fetching learner course list |
| Ready | Cards shown |
| Empty | No enrollments |
| Empty filtered | Filters match nothing |
| Error | List fetch failed; retry if reasonable |
| Refine open | User editing filters / sort |

**Status filters (Refine):** In-Progress, Not Started, Done, Not Enrolled, Upgraded.  
**Sort:** Last enrolled; Title (A–Z).

## Legacy behaviour

New routed screen; related **entry points** today:

| # | Area | Legacy does | Evidence |
|---|------|-------------|----------|
| 1 | Orientation Start — Go to My Courses | Completes orientation step locally; shows “My Courses is not built yet”; **no navigation** to a courses route | `apps/student-portal/src/app/features/orientation/start/start.component.ts:30-33`, `start.component.html:22-25` |
| 2 | Sign-in — returning learner | Success notice: “Signed in. My Courses is not built yet.”; **stays on sign-in** | `apps/student-portal/src/app/features/auth/sign-in/sign-in.component.ts:61-62` |
| 3 | Sign-in — first login learner | Redirects to `/orientation/overview` (unchanged) | `sign-in.component.ts:59-60` |

When L-01 ships: wire Start button and returning-learner sign-in to `/my-courses` (or chosen route).

## Open questions

| Item | Blocking? |
|------|-----------|
| Final route (`/my-courses` vs `/courses`) | Non-blocking for requirements if one default recorded in Phase 1 |
| Enrollment source: mock fixtures vs Django API first | Non-blocking for draft; affects Phase 1 / design |
| Show **% completed** on card vs only inside course | Non-blocking; proposal §3.2 detail is mainly inside course |
| Sample vendor courses for demo data | Non-blocking |

## API sketch

- Learner **enrollments** (or **my-courses**) read — list for signed-in user.
- Per item: course title, vendor/track label, VUE/exam id, passing grade rule text, progress status, last-enrolled sort key, resume entry id if applicable.

No HTTP tables or handler paths in this draft.

## Deps

| Depends on | Status |
|------------|--------|
| Sign-in (learner auth) | Shipped |
| Learner orientation | Shipped |
| Course interior (open from Begin/Resume) | Not built — downstream screen(s) |