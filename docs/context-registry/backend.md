# Backend (Django)

## Rules

- Code under **`apps/backend/`** — Django project `config`, apps: users, applicants, user_authentication, user_role, activity, etc.
- **Layout:** `domain/` (entities, use cases, interfaces), `infrastructure/`, `views/`, `serializers/` per module.
- **Config:** `apps/backend/config/settings/`; env via `.env` (see `.env.example`); `REPOSITORY_BACKEND` = `DJANGO` | `MEMORY`.
- **DB:** SQLite default (`db.sqlite3` in backend tree).
- **Tests:** `python manage.py test` from `apps/backend`; prefer going through `ConfigurationRepository` per module docs.
- Do not run Django settings in sandbox-only stubs marked not executed — follow module README / architecture notes.
- **HTTP errors:** Raise `common.exceptions.validation_error.ValidationError` (400 `message`) or `common.exceptions.conflict_error.ConflictError` (`code` + `message`, 409). Module `infrastructure/error_list/*` holds message strings only; `common.exceptions.exception_handler` maps exceptions — do not add module-specific exception types wired from `common`.

## In code

- **applicants** — Guest **RegisterApplicantUseCase** requires **course_id**, validates published course via **courses** **GetCourseUseCase.get_published_course_by_id**, persists **PENDING** (+ **course_id** on entity/model); superuser **user_id** POST still uses **CreateApplicantUseCase**. **ApproveApplicationUseCase** / **RejectApplicationUseCase** transition **PENDING** only; **POST** `…/approve/` and `…/reject/` (superuser). Admin list supports `?status=pending`; **LinkApplicantToUserUseCase** for **APPROVED** rows with null **user_id**; **UpdateApplicantUseCase** blocks workflow **application_status** / **user_id** via PUT. Migration `0005_applicant_course_and_review_fields`. Unit tests under `applicants/tests/unit/` (MEMORY backend).