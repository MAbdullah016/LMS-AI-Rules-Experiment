# Backend (Django)

## Rules

- Code under **`apps/backend/`** — Django project `config`, apps: users, applicants, user_authentication, user_role, activity, etc.
- **Layout:** `domain/` (entities, use cases, interfaces), `infrastructure/`, `views/`, `serializers/` per module.
- **Config:** `apps/backend/config/settings/`; env via `.env` (see `.env.example`); `REPOSITORY_BACKEND` = `DJANGO` | `MEMORY`.
- **DB:** SQLite default (`db.sqlite3` in backend tree).
- **Tests:** `python manage.py test` from `apps/backend`; prefer going through `ConfigurationRepository` per module docs.
- Do not run Django settings in sandbox-only stubs marked not executed — follow module README / architecture notes.

## In code

_(Filled during tasks.)_