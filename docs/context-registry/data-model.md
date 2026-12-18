# Data model

## Rules

- **Mock fixtures:** repo-root `backend/*.json` — graph for test API; document entity ids used in walkthroughs.
- **Django:** models under `apps/backend/*/models/`; migrations committed; SQLite for local default.
- **Applicant flow:** register creates applicant + tokens; subsequent apply steps use `/api/v1/applicants/me/...` with JWT.
- **Activity / users / roles:** separate Django apps; follow existing module boundaries (`domain`, `infrastructure`, `views`).
- Fixture changes for demos must stay consistent with `docs/WALKTHROUGH.md` (e.g. unique CNIC per register test).

## In code

- **`backend/learner_courses.json`** — enrollments keyed by `user_id`; wire fields match `LearnerCourseEnrollment` (snake_case). Dev learner `user_id: 1` has sample Pearson + vendor courses.
- **`backend/catalog_courses.json`** — published catalog rows for mock `GET /api/v1/catalog/courses/`; wire fields match `CatalogCourse` (no `slug` on public wire).
- **`courses.Course` (Django)** — marketing catalog row: `title`, `vendor_name`, `vue_exam_number`, `passing_grade_label`, `description`, `sort_order`, `status` (`draft` | `published` | `archived`), optional `slug`; archive-only (no hard delete). Public HTTP: `GET /api/v1/catalog/courses/` and `GET /api/v1/catalog/courses/<id>/` (published only). Administrator HTTP (`IsSuperUser` + JWT): `GET|POST /api/v1/admin/courses/`, `GET|PUT /api/v1/admin/courses/<id>/`, `POST /api/v1/admin/courses/<id>/archive/` (no DELETE). Wire: public `CatalogCourse`; admin `AdminCatalogCourse` (+ `slug`) in `shared/types/course/admin-catalog-course.types.ts`.