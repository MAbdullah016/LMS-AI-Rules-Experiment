# C-01 — Course catalog (draft)

## Metadata

| Field | Value |
|-------|--------|
| Ref | C-01 |
| Name | Course catalog |
| Role | Guest (prospective learner); read-only for signed-in users who are not admins |
| Type | Catalog / list + detail |
| App | `student-portal` (browse UI); data from `apps/backend` **`courses`** module (Django) |
| Route | `/courses` (proposed); detail `/courses/:id` or slug TBD in Phase 1 |
| Build order | 2 |
| Functional spec | `docs/specifications/course-catalog.md` § Course catalog |

## Context

Spoken checklist (Phase 0 ingest — SSH Pearson Skilling Suite; correct in chat if wrong):

| Question | Answer |
|----------|--------|
| Design files or design-canvas directory? | `ui.txt` (repo root). Marketing reference: [skillsharehub.com/pearson-vue/courses/](https://skillsharehub.com/pearson-vue/courses/). |
| Running / live reference? | Skills Share Hub Pearson marketing site (catalog + enroll funnel); product LMS not deployed yet. |
| Current server / environment URL(s)? | Local: `npm run student:dev` → `http://localhost:4200`; mock API `http://localhost:3000`; Django `apps/backend` when wired. |
| Related tickets or docs? | `docs/specifications/course-catalog.md`, `docs/product/constraints.md`, future apply flow with `course_id` (out of scope here). |
| Replace, port, or extend existing screen? | **New** public catalog. Today `student-portal` default is `/apply/register` with **segment** on register — not course pick. No in-app catalog yet. |
| Anything else? | Backend-first acceptable for MVP (API before Angular); guest Apply button may land on register with `course_id` in a later spec. |

## User goal

- Discover which certification tracks the institute offers (Pearson / vendor titles).
- Open a course for detail (description, VUE, passing-grade text).
- Choose **Apply** on a course so a later registration step receives that course (UI carries selection; form may not repeat course field).

## Layout

```
+------------------------------------------------------------------+
|  [Header: brand, Apply / Sign in — pattern TBD]                  |
+------------------------------------------------------------------+
|  Course catalog                                                  |
|                                                                  |
|  +------------------------+  +------------------------+          |
|  | Course title           |  | Course title           |          |
|  | Vendor                 |  | Vendor                 |          |
|  | VUE # (if any)         |  | ...                    |          |
|  | Grade for cert: …      |  |                        |          |
|  | [ View ] [ Apply ]     |  |                        |          |
|  +------------------------+  +------------------------+          |
|                                                                  |
|  (empty / loading / error)                                       |
+------------------------------------------------------------------+
```

Detail view: title, vendor, description, exam id, passing rule, primary **Apply**.

## States

| State | When |
|-------|------|
| Loading | Fetching published catalog |
| Ready | One or more course cards |
| Empty | No published courses |
| Error | List or detail fetch failed |
| Detail | Single published course |

## Legacy behaviour

None — new behaviour. Related today:

| # | Area | Legacy does | Evidence |
|---|------|-------------|----------|
| 1 | App entry | Redirect to `/apply/register` | `apps/student-portal/src/app/app.routes.ts` default redirect |
| 2 | Register form | **Segment** (demographic), not course catalog | `shared/utils/constants/applicant-options.ts` `SEGMENTS` |
| 3 | My Courses L-01 | **Enrolled** learner list post-sign-in — not public catalog | `docs/screens/student/L-01-my-courses.md` |

## Open questions

| Item | Blocking? |
|------|-----------|
| Route `/courses` vs `/catalog`; id vs slug in URLs | Non-blocking for requirements |
| Vendor filter on API vs client-only | Non-blocking |
| Pathway tier field vs sort_order + vendor only | Non-blocking |
| Mock API parity before Django for UI dev | Non-blocking |
| Apply navigation target and query param name (`course_id`) | Non-blocking until apply spec |

## API sketch

- **courses** collection read (published only) — paginated list.
- **course** item read by id (published only).
- Fields: title, vendor_name, vue_exam_number, passing_grade_label, description, sort_order; wire ids for apply handoff.

No HTTP tables or Django paths in this draft.

## Deps

| Depends on | Status |
|------------|--------|
| Django `courses` module (catalog API) | Not built — same functional spec; may ship API before UI |
| Course-linked apply / register | Not built — downstream |
| L-01 My Courses (enrollments) | Shipped — separate concern (assigned courses after account) |