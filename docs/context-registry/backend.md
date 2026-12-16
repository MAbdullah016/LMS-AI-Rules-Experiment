# Backend (Rules)

Django project under `apps/backend/` — Clean Architecture per app (`domain/`, `infrastructure/`, `models/`, `views/`, …).

## Authority

- **Users module:** `docs/architecture/users-architecture.md` (layering, API surface, repository contract, known gaps §16).
- **Setup & what is tested:** `apps/backend/README.md`.

## Testing

- Users use cases + memory repository: `cd apps/backend && python -m unittest discover -s users/tests -v`
- Django ORM/HTTP layers may be marked `NOT EXECUTED` in file docstrings until run on a machine with PyPI and migrations applied.

## Relationship to frontend

Mock API remains default for Angular proxies. Pointing `shared/services` base URL at Django is a configuration change once endpoints are verified — not a different handler architecture.

## In code

- `AUTH_USER_MODEL = "users.User"` in `apps/backend/config/settings/base.py`.
- API mount: `config/urls.py` includes `users.urls` under `api/v1/`.