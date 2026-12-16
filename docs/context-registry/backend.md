# Backend (Rules)

Django project under `apps/backend/` — Clean Architecture per app (`domain/`, `infrastructure/`, `models/`, `views/`, …).

## Authority

- **Users module:** [docs/architecture/users-architecture.md](../architecture/users-architecture.md) (layering, API surface, repository contract, known gaps §16).
- **Applicant lifecycle ADR:** [docs/architecture/adr-applicant-lifecycle-user-after-eligibility.md](../architecture/adr-applicant-lifecycle-user-after-eligibility.md).
- **Setup & what is tested:** [apps/backend/README.md](../../apps/backend/README.md).
- **Django apply delivery plan:** [docs/tasks/backend/DJ-apply-applicants-tasks.md](../tasks/backend/DJ-apply-applicants-tasks.md).

## Apply track (target architecture)

- **Applicants** owns public register (`POST /api/v1/register/applicant/`), eligibility (`GET /api/v1/applicants/eligibility/` when approved), and application lifecycle — not a separate `registration` Django app.
- **User Authentication** issues and verifies **applicant** JWTs (`applicant_id` claim), separate from user login tokens.
- **Users** is not created at register or on eligibility pass; Create Password (A-03) coordinates User + link later.
- **DJCLN-0** removes obsolete `registration` from `INSTALLED_APPS`, URL includes, and `repo_configuration` so the backend boots. Historical `apps/backend/registration/` sources stay in git (archival); validation is ported in **DJA01-1**; **DJA01-5** confirms runtime retirement without deleting that tree.

## Testing

- Users use cases + memory repository: `cd apps/backend && python -m unittest discover -s users/tests -v`
- Applicants Django gates (when implemented): see [testing.md](./testing.md) § Django apply track.
- Django ORM/HTTP layers may be marked `NOT EXECUTED` in file docstrings until run on a machine with PyPI and migrations applied.

## Relationship to frontend

**Mock API** remains the default for Angular dev proxies (`workflow.md` `dev_server` → `npm run student:dev`). Pointing `shared/services` at Django (`:8000`) is optional via env/proxy — see **DJINT-1** in DJ task file; handler architecture in `shared/services/` is unchanged.

## In code

- `AUTH_USER_MODEL = "users.User"` in `apps/backend/config/settings/base.py`.
- API mount: `apps/backend/config/urls.py` includes `users.urls`, `applicants.urls`, `user_authentication.urls` under `api/v1/`.
- **Note:** `config/urls.py` / `repo_configuration` may still reference `registration` until **DJCLN-0** is implemented.