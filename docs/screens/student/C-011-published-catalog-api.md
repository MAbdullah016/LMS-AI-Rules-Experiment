# Published catalog read API

## Metadata

| Field | Value |
|-------|--------|
| Screen id | C-011-published-catalog-api |
| Ref | C-011 |
| Name | Published catalog read API |
| App | `apps/backend` **courses** module |
| Route(s) | N/A (HTTP API only) |
| Roles | Anonymous public read |
| Type | API / read |
| Status | shipped |
| Functional spec | `docs/specifications/course-catalog.md` § Course catalog |

## Split

Status: Created

Split from: C-01 — `docs/screens/student/C-01-course-catalog.md`

Order: 1 of 2; after none

States: None

## Requirements

### Public published catalog API (read)

Anonymous clients receive only published courses; retired and draft catalog rows stay hidden from public read.

**R-C01-22**. WHEN an anonymous client requests the published courses collection, the courses module SHALL return only courses whose status is **published**, ordered by **sort order** ascending.

**R-C01-23**. WHEN an anonymous client requests a single course by id and that course is **published**, the courses module SHALL return that course’s catalog fields (title, vendor name, VUE or exam number, passing grade label, description, sort order, status, and stable id).

**R-C01-24**. WHEN an anonymous client requests a single course by id and the course is **draft** or **archived**, the courses module SHALL NOT return catalog content and SHALL indicate the course is not available to the public reader.

**R-C01-25**. The public catalog API SHALL NOT accept create, update, archive, or hard-delete mutations from anonymous or learner callers.

**R-C01-26**. The public catalog API SHALL NOT enroll a user or create an account.

## Summary

This gate introduces the Django **courses** module with anonymous **GET** list and **GET**-by-id for **published** catalog rows only. Draft and archived ids yield the same not-available outcome as an unknown id for public readers. There is no visible UI; consumers (starting with **C-012**) call the HTTP API. Persistence and domain types are owned here; **A-011** extends the same module with administrator mutations without changing the public read contract. Enrollments, applicants, and accounts are untouched.

**Order:** Build order **2** in `docs/screens/INDEX.md`; tasks file `docs/tasks/student/C011-tasks.md` (at `/run-decompose`).

## Layout

No page, panel, or dialog — HTTP responses only (R-C01-22–R-C01-26).

## Code shape

Legend: **★** new · **◇** call without change

~~~
┌ package courses (Django app) ★ ──────────────────────────────────┐
│ ┌ CourseEntity ★ ──────────────────────────────────────────────┐ │
│ │ id · title · vendor_name · vue_exam_number · passing_grade_label│ │
│ │ description · sort_order · status · slug (optional, stored)    │ │
│ └───────────────────────────────┬────────────────────────────────┘ │
│ ┌ GetCourseUseCase ★ ──────────┴────────────────────────────────┐ │
│ │ get_published_courses_page(limit, offset)                       │ │
│ │ get_published_course_by_id(course_id)                           │ │
│ └───────────────────────────────┬────────────────────────────────┘ │
│ ┌ CourseRepository (ABC) ★ ─────┴────────────────────────────────┐ │
│ │ get_paginated_published_courses · get_by_id                       │ │
│ └───────────────────────────────┬────────────────────────────────┘ │
│ ┌ PublishedCatalogCourseView ★ ─┴────────────────────────────────┐ │
│ │ GET only · AllowAny · no POST/PUT/PATCH/DELETE on this view       │ │
│ └──────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────┬───────────────────────────────────┘
                                 │ ◇ paginated_list_response (list)
                                 │ ◇ ConfigurationRepository.course_repository()
                                 ▼
┌ package repo_configuration ──────────────────────────────────────┐
│ ┌ ConfigurationRepository + course_repository() ★ ────────────────┐ │
│ └─────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────┘

┌ package shared-types (TypeScript) ★ ───────────────────────────────┐
│ ┌ CatalogCourse ★ · CatalogCourseStatus ★ ─────────────────────────┐ │
│ └──────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────┘
                              ▲
                              │ ◇ aligned with CourseResponseSerializer wire
┌ package shared/api ★ ──────────────────────────────────────────────┐
│ ┌ CatalogCoursesPageResponse ★ · CatalogCourseDetailResponse ★ ──┐ │
│ └──────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────┘

Not called from this surface: CreateCourseUseCase, PutCourseUseCase, ArchiveCourseUseCase; applicant register; learner enrollments; user creation.
~~~

**What this locks:** `GetCourseUseCase` published read methods, public catalog HTTP paths, `CatalogCourse` wire fields, repository port for published paging.

**What stays free:** Exact error JSON wording, pagination defaults, migration/seed scripts, admin views (A-011).

Verify: none yet

## Navigation

None — anonymous HTTP only. **C-012** opens student routes that call this API.

## API contracts

### Types (wire: snake_case)

```ts
// shared/types/course/catalog-course.types.ts (new)
type CatalogCourseStatus = 'draft' | 'published' | 'archived';

interface CatalogCourse {
  id: number;
  title: string;
  vendor_name: string;
  vue_exam_number: string | null;
  passing_grade_label: string;
  description: string | null;
  sort_order: number;
  status: CatalogCourseStatus; // always 'published' on these routes
}

// shared/api/response-models/catalog-courses.response.ts (new)
type CatalogCoursesPageResponse = {
  count: number;
  limit: number;
  offset: number;
  results: CatalogCourse[];
};

type CatalogCourseDetailResponse = CatalogCourse;
```

Field labels align with `LearnerCourseEnrollment` card headlines (title, vendor, VUE, passing grade) — catalog is not an enrollment row.

### Errors

```ts
// shared/api/response-models/catalog-course.errors.ts (new)
type CatalogCourseNotAvailableError = {
  // standard ValidationError / DRF error envelope used elsewhere in backend
};
```

Public detail when draft, archived, or missing: same not-found class (R-C01-24).

### Provider HTTP

| Method | Path | Request | Response | Error |
|--------|------|---------|----------|-------|
| GET | `/api/v1/catalog/courses/` | query `limit`, `offset` (pagination) | `CatalogCoursesPageResponse` | pagination validation |
| GET | `/api/v1/catalog/courses/<course_id>/` | — | `CatalogCourseDetailResponse` | not available (draft/archived/missing) |

No POST, PUT, PATCH, DELETE on these paths (R-C01-25).

**Checked:** `apps/backend/courses/` — `GetCourseUseCase`, `PublishedCatalogCourseView`, `courses/tests/unit/` (13 tests, `REPOSITORY_BACKEND=MEMORY`); consumer **C-012** for handlers/mock.

**Python mirror:** `courses.serializers.CourseResponseSerializer` matches `CatalogCourse` wire shape; unit tests lock domain via `ConfigurationRepository.course_repository()` + memory repo (`users` test style).