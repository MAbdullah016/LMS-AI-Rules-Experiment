# A-01 — Manage course catalog (draft)

## Metadata

| Field | Value |
|-------|--------|
| Ref | A-01 |
| Name | Manage course catalog |
| Role | Administrator |
| Type | Admin / CRUD |
| App | `admin-portal` (UI TBD — not started); mutations via `apps/backend` **`courses`** module |
| Route | TBD (e.g. `/courses`) |
| Build order | 3 |
| Functional spec | `docs/specifications/course-catalog.md` § Course catalog (admin responsibilities + backend intent) |

## Context

Same ingest session as C-01 — see `docs/screens/drafts/student/C-01-course-catalog-draft.md` Context table. **Admin UI** may lag **REST API**; operators can use API tools until `admin-portal` exists.

## User goal

- Create and edit catalog courses (draft content).
- Publish courses so guests see them on C-01.
- **Archive** retired courses (no hard delete).

## Layout

```
+------------------------------------------------------------------+
|  [Admin shell — TBD]                                             |
+------------------------------------------------------------------+
|  Courses                                    [ + Add course ]       |
|  +----------------------------------------------------------------+
|  | Title | Vendor | Status | Sort | Actions (Edit, Archive)     |
|  +----------------------------------------------------------------+
+------------------------------------------------------------------+
```

Edit form: title, vendor, VUE, passing grade label, description, sort order, slug (optional), status (draft / published — archive via dedicated action).

## States

| State | When |
|-------|------|
| List loading / ready / empty / error | Admin course list |
| Editing draft or published | Form |
| Archiving | Confirm archive; course becomes archived |

## Legacy behaviour

None — `admin-portal` not started; no prior course CMS in repo.

## Open questions

| Item | Blocking? |
|------|-----------|
| Admin portal shell vs API-only MVP | Non-blocking — backend tasks can proceed first |
| Archive as `POST …/archive` vs dedicated action in UI | Non-blocking; must use `ArchiveCourseUseCase` |
| Activity audit for create/update/archive | Non-blocking |

## API sketch

- **courses** create, update (admin).
- **course** archive (admin) — not delete.
- **courses** list all statuses (admin paginated).
- **course** read by id any status (admin).

## Deps

| Depends on | Status |
|------------|--------|
| Django `courses` module | Not built |
| Admin auth (superuser / ADMIN role) | Partial — Django superuser pattern exists |
| C-01 public catalog | Draft — consumes published subset of same data |