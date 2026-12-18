# Courses admin API

## Metadata

| Field | Value |
|-------|--------|
| Screen id | A-011-courses-admin-api |
| Ref | A-011 |
| Name | Courses admin API |
| App | `apps/backend` **courses** module |
| Route(s) | N/A (HTTP API only) |
| Roles | Administrator |
| Type | API / CRUD |
| Status | shipped |
| Functional spec | `docs/specifications/course-catalog.md` § Course catalog |

## Split

Status: Created

Split from: A-01 — `docs/screens/admin/A-01-manage-courses.md`

Order: 1 of 2; after C-011

States: None

## Requirements

### Access

Only administrators manage catalog content; guests and learners cannot mutate catalog rows through the admin API.

**R-A01-01**. WHEN a caller without administrator permission attempts to create, update, or archive a course through the courses module, the courses module SHALL reject the attempt and SHALL NOT apply the mutation.

### Admin course list

Administrators can request a paginated catalog list that includes every course status.

**R-A01-04**. WHEN an administrator requests the admin courses collection, the courses module SHALL return courses in every status (**draft**, **published**, **archived**) with paginated results suitable for an operator table.

### Create and update

Administrators maintain marketing and exam metadata; new courses start as draft unless the save explicitly publishes.

**R-A01-11**. WHEN an administrator creates a course, the courses module SHALL persist title, vendor name, optional VUE or exam number, passing grade label, optional description, sort order, optional slug, and status, and SHALL run the create through **CreateCourseUseCase**.

**R-A01-12**. WHEN an administrator creates a course without specifying status, the stored status SHALL be **draft**.

**R-A01-13**. WHEN an administrator updates a course, the courses module SHALL apply changes through **PutCourseUseCase** and SHALL allow setting status to **published** as part of publish-ready content.

**R-A01-15**. WHEN an administrator requests a single course by id with admin permission, the courses module SHALL return that course for **draft**, **published**, or **archived** status.

### Archive (no hard delete)

Retired courses are archived, not destroyed, so future application links keep a stable course id.

**R-A01-16**. WHEN an administrator archives a course, the courses module SHALL set status to **archived** only through **ArchiveCourseUseCase**.

**R-A01-17**. The courses module SHALL NOT expose an operator-facing hard delete or destroy-row API for catalog courses.

### Catalog invariants

The module stays a catalog only — no enrollments or accounts.

**R-A01-20**. The courses module SHALL NOT create user accounts or enrollment rows as part of catalog create, update, or archive.

**R-A01-21**. Domain and use-case layers SHALL NOT import Django or DRF types, matching the **users** module clean-architecture boundary.

**R-A01-22**. WHEN an administrator sets a course status to **archived**, the courses module SHALL NOT do so through **PutCourseUseCase** (only **ArchiveCourseUseCase** may set **archived**).

## Summary

This gate adds **administrator-only** HTTP on the existing Django **courses** module: paginated list and detail for **draft**, **published**, and **archived** rows; **create** and **update** (including publish via status **published**); and **archive** through a dedicated flow that always calls **ArchiveCourseUseCase**. Public **`/api/v1/catalog/courses/`** from **C-011** stays anonymous **GET** of published rows only — admin routes use a separate prefix. Callers without operator permission are rejected and no mutation is applied. No hard delete, enrollments, applicants, or account creation. **A-012** consumes these endpoints in `admin-portal`.

**Order:** Build order **3** in `docs/screens/INDEX.md`; tasks file `docs/tasks/admin/A011-tasks.md` (at `/run-decompose`).

## Layout

No page, panel, or dialog — HTTP responses only (R-A01-01, R-A01-04, R-A01-11–R-A01-17, R-A01-20–R-A01-22).

## Code shape

Legend: **★** new · **+** changed · **◇** call without change

~~~
┌ package courses (Django app) ────────────────────────────────────┐
│ ┌ GetCourseUseCase + ──────────┐                                   │
│ │ get_admin_courses_page() ★   │                                   │
│ │ get_course_by_id_for_admin() ★│                                  │
│ │ get_published_* ◇            │                                   │
│ └──────────────┬───────────────┘                                   │
│ ┌ CreateCourseUseCase ★ ───────┴────────────────────────────────┐  │
│ │ create_course() — default status draft when omitted (R-A01-12) │  │
│ └──────────────┬──────────────────────────────────────────────────┘  │
│ ┌ PutCourseUseCase ★ ──────────┴────────────────────────────────┐  │
│ │ put_course() — may set published; rejects status archived      │  │
│ │ (R-A01-13, R-A01-22)                                           │  │
│ └──────────────┬──────────────────────────────────────────────────┘  │
│ ┌ ArchiveCourseUseCase ★ ──────┴────────────────────────────────┐  │
│ │ archive_course() — only path to status archived (R-A01-16)    │  │
│ └──────────────┬──────────────────────────────────────────────────┘  │
│ ┌ CourseBoundaries + ──────────┴────────────────────────────────┐  │
│ │ input_boundary() ★ · output_boundary() ◇                       │  │
│ └──────────────┬──────────────────────────────────────────────────┘  │
│ ┌ CourseRepository port + ─────┴──────────────────────────────────┐│
│ │ create · get_by_id ◇ · update ★ · get_paginated_published ◇      ││
│ │ get_paginated_all_courses ★                                      ││
│ └──────────────┬───────────────────────────────────────────────────┘│
│ ┌ AdminCourseView ★ ───────────┴───────────────────────────────────┐ │
│ │ GET list/detail · POST create · PUT update                       │ │
│ │ IsSuperUser + IsAuthenticated ◇ · no DELETE (R-A01-17)         │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│ ┌ AdminArchiveCourseView ★ ────────────────────────────────────────┐ │
│ │ POST archive by course id → ArchiveCourseUseCase only            │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│ ┌ PublishedCatalogCourseView ◇ ─ unchanged public GET only         │
└──────────────────────────────┬───────────────────────────────────────┘
                               │ ◇ paginated_list_response
                               │ ◇ ConfigurationRepository.course_repository()
                               ▼
┌ package repo_configuration ──────────────────────────────────────┐
│ ┌ ConfigurationRepository.course_repository() ◇ ──────────────────┐│
└──────────────────────────────────────────────────────────────────┘

┌ package shared-types ──────────────────────────────────────────────┐
│ ┌ CatalogCourse · CatalogCourseStatus ◇ ───────────────────────────┐│
│ └──────────────────────────────────────────────────────────────────┘│
│ ┌ AdminCatalogCourse ★ · AdminCatalogCourseWrite ★ ───────────────┐│
│ │ write includes optional slug; public CatalogCourse unchanged     ││
│ └──────────────────────────────────────────────────────────────────┘│
└──────────────────────────────┬─────────────────────────────────────┘
                               ▲
┌ package shared/api ★ ──────────┴─────────────────────────────────────┐
│ ┌ AdminCatalogCoursesPageResponse ★ · AdminCatalogCourseDetailResponse ★ │
│ ┌ CatalogCourseCreateRequest ★ · CatalogCourseUpdateRequest ★         │
│ └─────────────────────────────────────────────────────────────────────┘
└─────────────────────────────────────────────────────────────────────┘

Not called from this surface: applicant register; learner enrollments; user creation; DELETE/destroy row APIs; mutations on `/api/v1/catalog/courses/`.
~~~

**What this locks:** Admin HTTP prefix separate from public catalog; **CreateCourseUseCase**, **PutCourseUseCase** (no archive status), **ArchiveCourseUseCase**; admin list/detail across all statuses; operator permission gate; **AdminCatalogCourse** wire (includes optional **slug**); shared admin request/response types.

**What stays free:** Exact 403/401 wording; pagination defaults; archive subpath name (`…/archive/` vs action body); validation copy; Django **CourseRepository** ABC formalization if repos already satisfy the port informally.

Verify: `courses/tests/unit/test_get_course_usecase.py`, `test_published_catalog_view.py` lock public read only — **none yet** for admin mutations.

## Navigation

None in a browser — authenticated HTTP only. Operators send **JWT** (same administrator sign-in posture as **`users`** / **`applicants`** admin endpoints). **A-012** will route administrators into UI flows that call these APIs. Guests and learners have no admin catalog routes.

## API contracts

### Types (wire: snake_case)

Public **`CatalogCourse`** stays unchanged (no **slug** on anonymous catalog responses per **C-011**).

```ts
// shared/types/course/admin-catalog-course.types.ts (new)
import type { CatalogCourse } from './catalog-course.types';

/** Administrator list/detail — all statuses; optional slug stored server-side. */
export interface AdminCatalogCourse extends CatalogCourse {
  slug: string | null;
}

// shared/api/response-models/admin-catalog-courses.response.ts (new)
export type AdminCatalogCoursesPageResponse = {
  count: number;
  limit: number;
  offset: number;
  results: AdminCatalogCourse[];
};

export type AdminCatalogCourseDetailResponse = AdminCatalogCourse;

// shared/api/request-models/catalog-course-admin.requests.ts (new)
import type { CatalogCourseStatus } from '../../types/course/catalog-course.types';

export type CatalogCourseCreateRequest = {
  title: string;
  vendor_name: string;
  vue_exam_number?: string | null;
  passing_grade_label: string;
  description?: string | null;
  sort_order?: number;
  status?: CatalogCourseStatus; // omit → draft (R-A01-12)
  slug?: string | null;
};

export type CatalogCourseUpdateRequest = Partial<CatalogCourseCreateRequest> & {
  // status may be draft or published only via PUT; archived forbidden (R-A01-22)
  status?: 'draft' | 'published';
};
```

**Python mirror:** `AdminCourseResponseSerializer` (or extended admin serializer) matches **AdminCatalogCourse**; create/update request serializers validate required title/vendor and map into **CourseDataInterface**.

### Errors

```ts
// extends catalog-course.errors.ts or admin-specific envelope
// — permission denied (non-operator)
// — course not found (admin detail / put / archive)
// — validation (entity + use-case guards, including archived via PUT)
```

### Provider HTTP

Administrative routes are **not** under `/api/v1/catalog/courses/` (public read contract **C-011**).

| Method | Path | Request | Response | Error |
|--------|------|---------|----------|-------|
| GET | `/api/v1/admin/courses/` | query `limit`, `offset` | `AdminCatalogCoursesPageResponse` | pagination; 403 if not operator |
| GET | `/api/v1/admin/courses/<course_id>/` | — | `AdminCatalogCourseDetailResponse` | not found; 403 |
| POST | `/api/v1/admin/courses/` | `CatalogCourseCreateRequest` | `AdminCatalogCourseDetailResponse` | validation; 403 |
| PUT | `/api/v1/admin/courses/<course_id>/` | `CatalogCourseUpdateRequest` | `AdminCatalogCourseDetailResponse` | not found; validation (incl. rejected **archived** status); 403 |
| POST | `/api/v1/admin/courses/<course_id>/archive/` | — | `AdminCatalogCourseDetailResponse` (**archived**) | not found; 403 |

No **DELETE** (or destroy) on catalog courses (R-A01-17). Archive always **POST** `…/archive/` → **ArchiveCourseUseCase** (parent open question **Answered**).

**Checked:** `apps/backend/courses/` — public **C-011** + admin `AdminCourseView`, `AdminArchiveCourseView`, create/put/archive use cases, `AdminCourseResponseSerializer` (+ **slug**); `courses/tests/unit/` (41 tests, `REPOSITORY_BACKEND=MEMORY`); consumer **A-012**.