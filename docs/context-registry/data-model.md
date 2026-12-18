# Data model

## Rules

- **Mock fixtures:** repo-root `backend/*.json` — graph for test API; document entity ids used in walkthroughs.
- **Django:** models under `apps/backend/*/models/`; migrations committed; SQLite for local default.
- **Applicant flow:** guest register creates applicant + tokens (interim JWT); **A-021** adds **course_id**, review statuses (`pending` | `approved` | `rejected`), **rejection_reason**, admin approve/reject/list filter; wizard `/applicants/me/...` paths remain for legacy rows until retired.
- **Activity / users / roles:** separate Django apps; follow existing module boundaries (`domain`, `infrastructure`, `views`).
- Fixture changes for demos must stay consistent with `docs/WALKTHROUGH.md` (e.g. unique CNIC per register test).

## In code

- **`backend/learner_courses.json`** — enrollments keyed by `user_id`; wire fields match `LearnerCourseEnrollment` (snake_case). Dev learner `user_id: 1` has sample Pearson + vendor courses.
- **`backend/catalog_courses.json`** — published catalog rows for mock `GET /api/v1/catalog/courses/`; wire fields match `CatalogCourse` (no `slug` on public wire).
- **`applicants.Applicant` (Django)** — guest apply row: demographics, **application_status**, optional **user_id**, **course_id** (FK to published catalog course for new applies), optional **rejection_reason**; guest `POST /api/v1/applicants/`; admin list/detail/put plus **POST …/approve/** and **POST …/reject/**.
- **`courses.Course` (Django)** — marketing catalog row: `title`, `vendor_name`, `vue_exam_number`, `passing_grade_label`, `description`, `sort_order`, `status` (`draft` | `published` | `archived`), optional `slug`; archive-only (no hard delete). Public HTTP: `GET /api/v1/catalog/courses/` and `GET /api/v1/catalog/courses/<id>/` (published only). Administrator HTTP (`IsSuperUser` + JWT): `GET|POST /api/v1/admin/courses/`, `GET|PUT /api/v1/admin/courses/<id>/`, `POST /api/v1/admin/courses/<id>/archive/` (no DELETE). Wire: public `CatalogCourse`; admin `AdminCatalogCourse` (+ `slug`) in `shared/types/course/admin-catalog-course.types.ts`.