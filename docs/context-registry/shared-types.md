# Shared types

## Rules

- **`shared/api`:** envelope + request/response DTOs (types only).
- **`shared/types`:** domain entities (applicant, user, eligibility, etc.) — one folder per entity.
- No runtime logic in `api/` or `types/`; no Angular imports.
- Path alias: `@lms/api`, `@lms/types`.
- Keep DTOs aligned with Django serializers and mock JSON shapes; one source of field names (snake_case on wire).

## In code

- **`shared/types/course/learner-course.types.ts`** — `LearnerCourseStatus`, `LearnerCourseEnrollment` (wire snake_case).
- **`shared/api/response-models/my-courses.response.ts`** — `MyCoursesListResponse`.