# Manage course catalog

## Metadata

| Field | Value |
|-------|--------|
| Screen id | A-01-manage-courses |
| Ref | A-01 |
| Name | Manage course catalog |
| App | `admin-portal` (UI TBD); mutations via `apps/backend` **courses** module |
| Route(s) | TBD (e.g. `/courses`) |
| Roles | Administrator |
| Type | Admin / CRUD |
| Status | requirements |
| Functional spec | `docs/specifications/course-catalog.md` § Course catalog (admin + backend intent) |

## Context

Same ingest session as C-01 — see `docs/screens/student/C-01-course-catalog.md` **Context** table. Admin UI may lag the REST API; operators may use API tools until `admin-portal` exists.

## Legacy behaviour

None — new behaviour. `admin-portal` is not started; no prior course CMS in repo.

Covered: None  
Out of scope: None

## States

| # | State | Entered when | Leaves to | Who or what triggers it |
|---|--------|--------------|-----------|-------------------------|
| 1 | ListLoading | Administrator opens the course list and the admin catalog fetch starts | ListReady, ListEmpty, ListError, or Unauthorized | Surface open or refresh |
| 2 | ListReady | Admin catalog fetch succeeds with at least one course | FormCreate, FormEdit, ArchiveConfirm, ListLoading, ListError, Unauthorized | Successful list |
| 3 | ListEmpty | Admin catalog fetch succeeds with zero courses | FormCreate, ListLoading, ListError, Unauthorized | Successful empty list |
| 4 | ListError | Admin catalog list fetch fails | ListLoading, Unauthorized | Failed list; administrator activates **Retry** when shown |
| 5 | Unauthorized | Administrator is not permitted to manage the catalog | None | Missing or insufficient admin credentials |
| 6 | FormCreate | Administrator starts **Add course** | ListReady, ListEmpty, ListError, Unauthorized | Opens create form |
| 7 | FormEdit | Administrator opens **Edit** on a row | ListReady, ArchiveConfirm, ListError, Unauthorized | Opens edit form for one course |
| 8 | ArchiveConfirm | Administrator chooses **Archive** on a course | ListLoading, ListReady, ListError, Unauthorized | Confirms archive intent |
| 9 | SessionEnded | Administrator session ends while any state above is active | None | Sign out, expiry, or browser closed |

## Requirements

### Access

Only administrators manage catalog content; guests and learners cannot mutate catalog rows through the admin API.

**R-A01-01**. WHEN a caller without administrator permission attempts to create, update, or archive a course through the courses module, the courses module SHALL reject the attempt and SHALL NOT apply the mutation.

**R-A01-02**. WHEN Unauthorized is active on the admin surface, the UI SHALL NOT show editable catalog controls as if the user were an administrator.

**R-A01-03**. WHEN SessionEnded occurs while FormCreate or FormEdit is active, the surface SHALL return to a signed-out or blocked state and SHALL NOT silently keep showing editable catalog fields as an administrator.

### Admin course list

Administrators see every catalog course regardless of status and open create or edit flows from the list.

**R-A01-04**. WHEN an administrator requests the admin courses collection, the courses module SHALL return courses in every status (**draft**, **published**, **archived**) with paginated results suitable for an operator table.

**R-A01-05**. WHEN ListLoading is active, the admin surface SHALL show a loading indicator and SHALL NOT show course rows as if loaded.

**R-A01-06**. WHEN ListReady is active, the surface SHALL show a **Courses** heading, **Add course**, and one row per course with at least title, vendor, status, and sort order visible.

**R-A01-07**. WHEN ListEmpty is active, the surface SHALL show an empty message and SHALL still offer **Add course**.

**R-A01-08**. WHEN ListError is active, the surface SHALL show that courses could not be loaded and SHALL offer **Retry**; WHEN the administrator activates **Retry**, the surface SHALL attempt the admin list fetch again.

**R-A01-09**. WHEN the administrator activates **Add course**, the surface SHALL enter FormCreate.

**R-A01-10**. WHEN the administrator activates **Edit** on a row, the surface SHALL enter FormEdit for that course.

### Create and update

Administrators maintain marketing and exam metadata; new courses start as draft unless the save explicitly publishes.

**R-A01-11**. WHEN an administrator creates a course, the courses module SHALL persist title, vendor name, optional VUE or exam number, passing grade label, optional description, sort order, optional slug, and status, and SHALL run the create through **CreateCourseUseCase**.

**R-A01-12**. WHEN an administrator creates a course without specifying status, the stored status SHALL be **draft**.

**R-A01-13**. WHEN an administrator updates a course, the courses module SHALL apply changes through **PutCourseUseCase** and SHALL allow setting status to **published** as part of publish-ready content.

**R-A01-14**. WHEN an administrator saves FormCreate or FormEdit with invalid required fields (empty title or vendor name), the surface SHALL show validation errors and SHALL NOT treat the course as saved.

**R-A01-15**. WHEN an administrator requests a single course by id with admin permission, the courses module SHALL return that course for **draft**, **published**, or **archived** status.

### Archive (no hard delete)

Retired courses are archived, not destroyed, so future application links keep a stable course id.

**R-A01-16**. WHEN an administrator archives a course, the courses module SHALL set status to **archived** only through **ArchiveCourseUseCase**.

**R-A01-17**. The courses module SHALL NOT expose an operator-facing hard delete or destroy-row API for catalog courses.

**R-A01-18**. WHEN ArchiveConfirm completes successfully, the archived course SHALL remain retrievable on the admin list and admin detail and SHALL NOT appear on the public published catalog (C-01).

Example: published Azure track archived → admin list shows status **archived**; guest `/courses` no longer lists it.

**R-A01-19**. WHEN an administrator activates **Archive** in the UI, the surface SHALL require confirmation before calling the archive action.

### Catalog invariants

The module stays a catalog only — no enrollments or accounts.

**R-A01-20**. The courses module SHALL NOT create user accounts or enrollment rows as part of catalog create, update, or archive.

**R-A01-21**. Domain and use-case layers SHALL NOT import Django or DRF types, matching the **users** module clean-architecture boundary.

**R-A01-22**. WHEN an administrator sets a course status to **archived**, the courses module SHALL NOT do so through **PutCourseUseCase** (only **ArchiveCourseUseCase** may set **archived**).

## Open Questions

- Admin-portal shell vs API-only MVP for first delivery.
  Recommended: ship **courses** REST and use cases first; admin UI states still describe the eventual portal even if tasks implement API-only initially.
  **Answered:** API-first delivery is acceptable; A-01 requirements cover both API contracts and admin UI behaviour when the portal exists.

- Archive HTTP shape (`POST …/archive` vs status-only **PUT**).
  Recommended: one dedicated archive route or action that always invokes **ArchiveCourseUseCase** — functional spec allows implementer choice but forbids bypassing the use case.
  **Answered:** any HTTP pattern is fine if every archive path calls **ArchiveCourseUseCase** only.

- Activity audit on create, update, archive.
  Recommended: optional for MVP, same posture as other backend modules unless compliance requires it.
  **Answered:** no audit trail requirement in MVP.

## Split

Status: Created

Split into: A-011, A-012

## Pieces

| # | Ref | Spec | Title | Requirements | States | After | Why separable |
|---|-----|------|-------|--------------|--------|-------|---------------|
| 1 | A-011 | `docs/screens/admin/A-011-courses-admin-api.md` | Ship courses admin API | R-A01-01, R-A01-04, R-A01-11, R-A01-12, R-A01-13, R-A01-15, R-A01-16, R-A01-17, R-A01-20, R-A01-21, R-A01-22 | None | C-011 (extends same `courses` module / persistence owner) | Create, update, archive, admin list/detail pass/fail without `admin-portal`; operators use API tools |
| 2 | A-012 | `docs/screens/admin/A-012-admin-catalog-ui.md` | Ship admin-portal catalog UI | R-A01-02, R-A01-03, R-A01-05, R-A01-06, R-A01-07, R-A01-08, R-A01-09, R-A01-10, R-A01-14, R-A01-18, R-A01-19 | ListLoading, ListReady, ListEmpty, ListError, Unauthorized, FormCreate, FormEdit, ArchiveConfirm, SessionEnded | 1 (needs admin courses API) | CRUD screens are separate merge from backend; portal not started today |

## Coverage

| Parent requirement | Piece |
|---|---|
| R-A01-01 | 1 |
| R-A01-02 | 2 |
| R-A01-03 | 2 |
| R-A01-04 | 1 |
| R-A01-05 | 2 |
| R-A01-06 | 2 |
| R-A01-07 | 2 |
| R-A01-08 | 2 |
| R-A01-09 | 2 |
| R-A01-10 | 2 |
| R-A01-11 | 1 |
| R-A01-12 | 1 |
| R-A01-13 | 1 |
| R-A01-14 | 2 |
| R-A01-15 | 1 |
| R-A01-16 | 1 |
| R-A01-17 | 1 |
| R-A01-18 | 2 |
| R-A01-19 | 2 |
| R-A01-20 | 1 |
| R-A01-21 | 1 |
| R-A01-22 | 1 |

## Shared contracts

| Contract | Owner | Also used by |
|---|---|---|
| Administrator `POST` / `PUT` / archive course | 1 | 2 |
| Administrator paginated courses collection (all statuses) | 1 | 2 |
| Administrator course by id (any status) | 1 | 2 |
| `CreateCourseUseCase`, `PutCourseUseCase`, `ArchiveCourseUseCase` | 1 | 2 |