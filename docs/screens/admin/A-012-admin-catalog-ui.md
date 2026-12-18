# Admin-portal catalog UI

## Metadata

| Field | Value |
|-------|--------|
| Screen id | A-012-admin-catalog-ui |
| Ref | A-012 |
| Name | Admin-portal catalog UI |
| App | `admin-portal` |
| Route(s) | TBD (e.g. `/courses`) |
| Roles | Administrator |
| Type | Admin / CRUD |
| Status | requirements |
| Functional spec | `docs/specifications/course-catalog.md` § Course catalog |

## Split

Status: Created

Split from: A-01 — `docs/screens/admin/A-01-manage-courses.md`

Order: 2 of 2; after A-011

States: ListLoading, ListReady, ListEmpty, ListError, Unauthorized, FormCreate, FormEdit, ArchiveConfirm, SessionEnded

## Requirements

### Access

Only administrators manage catalog content; guests and learners cannot mutate catalog rows through the admin API.

**R-A01-02**. WHEN Unauthorized is active on the admin surface, the UI SHALL NOT show editable catalog controls as if the user were an administrator.

**R-A01-03**. WHEN SessionEnded occurs while FormCreate or FormEdit is active, the surface SHALL return to a signed-out or blocked state and SHALL NOT silently keep showing editable catalog fields as an administrator.

### Admin course list

Administrators see every catalog course regardless of status and open create or edit flows from the list.

**R-A01-05**. WHEN ListLoading is active, the admin surface SHALL show a loading indicator and SHALL NOT show course rows as if loaded.

**R-A01-06**. WHEN ListReady is active, the surface SHALL show a **Courses** heading, **Add course**, and one row per course with at least title, vendor, status, and sort order visible.

**R-A01-07**. WHEN ListEmpty is active, the surface SHALL show an empty message and SHALL still offer **Add course**.

**R-A01-08**. WHEN ListError is active, the surface SHALL show that courses could not be loaded and SHALL offer **Retry**; WHEN the administrator activates **Retry**, the surface SHALL attempt the admin list fetch again.

**R-A01-09**. WHEN the administrator activates **Add course**, the surface SHALL enter FormCreate.

**R-A01-10**. WHEN the administrator activates **Edit** on a row, the surface SHALL enter FormEdit for that course.

### Create and update

Administrators maintain marketing and exam metadata; new courses start as draft unless the save explicitly publishes.

**R-A01-14**. WHEN an administrator saves FormCreate or FormEdit with invalid required fields (empty title or vendor name), the surface SHALL show validation errors and SHALL NOT treat the course as saved.

### Archive (no hard delete)

Retired courses are archived, not destroyed, so future application links keep a stable course id.

**R-A01-18**. WHEN ArchiveConfirm completes successfully, the archived course SHALL remain retrievable on the admin list and admin detail and SHALL NOT appear on the public published catalog (C-01).

Example: published Azure track archived → admin list shows status **archived**; guest `/courses` no longer lists it.

**R-A01-19**. WHEN an administrator activates **Archive** in the UI, the surface SHALL require confirmation before calling the archive action.