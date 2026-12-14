# Backend — Django (Clean Architecture)

Per direction to stop building around mock JSON and start the real Django
backend directly: this is that backend, starting with the **User
Management System** (Admin / Learner / Instructor roles), built with the
Clean Architecture layering specified — domain entities, use cases,
repository interfaces, infrastructure implementations, Django models,
serializers, views.

## What's actually been tested, and what hasn't

Be precise about this rather than assuming — it matters for what you trust
without re-checking:

**Actually run, right now, with real Python — ✅ verified:**
- `users/domain/` (entities, errors) — plain dataclasses/exceptions, zero framework dependency
- `users/domain/application/usecases/` — `CreateUser`, `GetUser`, `UpdateUser`, `DeleteUser`, `ListUsers`, `AuthenticateUser`
- `users/infrastructure/repository/memory/` — the in-memory repository these tests run against
- `users/tests/` — 26 tests, all passing: `cd apps/backend && python3 -m unittest discover -s users/tests -v`

**Written carefully, NOT executed here — Django itself could not be
installed in this sandbox (`pypi.org`/`files.pythonhosted.org` blocked by
the session's network policy, despite being listed as allowed — a sandbox
limitation, not a design choice):**
- `users/models/user.py` — the custom Django user model
- `users/infrastructure/repository/djangodb/` — the real repository, implementing the exact same interface the tested use cases already depend on
- `users/serializers/`, `users/views/`, `users/urls.py`
- `config/settings/`, `config/urls.py`, `manage.py`, `wsgi.py`, `asgi.py`

Every one of those files is marked `NOT EXECUTED IN THIS SANDBOX` in its
own docstring — that marker is the source of truth on what still needs a
real run, not this README.

**Why this split is safe, not just an excuse:** the whole point of the
repository-interface boundary is that the tested use cases don't know or
care whether `InMemoryUserRepository` or `DjangoUserRepository` is behind
them. If `DjangoUserRepository` correctly implements `UserRepository`
(same method signatures, same return types), the use case logic that's
already proven correct behaves identically against a real database. What
*hasn't* been verified is Django-specific mechanics that don't exist in
the interface at all — migrations actually running, the ORM's exact query
behavior, JWT token issuance, URL routing, serializer validation errors.

## Run it for real, on a machine with PyPI access

```bash
cd apps/backend
python3 -m venv .venv && source .venv/bin/activate    # or your preferred venv tool
pip install -r requirements.txt
cp .env.example .env

python manage.py check                 # first real signal — catches import/config errors fast
python manage.py makemigrations instructors 
python manage.py makemigrations classes
python manage.py makemigrations branches
python manage.py makemigrations activity
python manage.py makemigrations user_role
python manage.py makemigrations user_authentication
python manage.py makemigrations users
python manage.py migrate
python manage.py createsuperuser        # make yourself an ADMIN to log into the Admin Portal

python manage.py runserver 8000
```

Then smoke-test the endpoints that matter most:

```bash
# Login — response shape matches shared/services/test/ exactly
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"you@example.com","password":"yourpassword"}'

# List users (needs the access token from above)
curl http://localhost:8000/api/v1/users/ \
  -H "Authorization: Bearer <access_token>"
```

If `python manage.py check` or `makemigrations` surface anything, that's
exactly the kind of Django-specific issue this sandbox couldn't catch —
expected, not a sign the architecture is wrong.

## Directory structure

```
apps/backend/
├── manage.py
├── requirements.txt
├── .env.example
├── config/                    ← Django project config
│   ├── settings/
│   │   ├── base.py            ← shared settings
│   │   └── development.py     ← SQLite (dev-only default, not a DB decision — see file docstring)
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── users/                     ← first Clean Architecture app; classes/bookings/schedules/etc. follow this same shape
    ├── domain/
    │   ├── entities/user.py               ← framework-agnostic User dataclass
    │   ├── errors/user_errors.py          ← domain exceptions
    │   └── application/
    │       ├── interfaces/user_data.py  
    │       └── usecases/                       ← one file per operation, per spec
    │           ├── create_user.py
    │           ├── get_user.py
    │           ├── update_user.py
    │           ├── delete_user.py
    │           ├── list_users.py
    │           └── authenticate_user.py
    ├── infrastructure/repository/
    │   ├── memory/user.py   ← used by tests
    │   └── djangodb/user.py     ← used by the real app
    ├── models/user.py             ← Django model (AUTH_USER_MODEL)
    ├── serializers/user_serializer.py
    ├── views/user_views.py
    ├── urls.py
    └── tests/                     ← run these NOW, no Django needed
```

## How this meets the User Management requirement

- **Roles**: `UserRole` enum (`ADMIN` / `LEARNER` / `INSTRUCTOR`) — same three roles used throughout the domain layer and the Django model's `choices`.
- **CRUD use cases**: `CreateUser`, `GetUser`, `UpdateUser`, `DeleteUser`, `ListUsers` — five separate files, no shared "UserService" god-object.
- **Auth**: `AuthenticateUser` validates credentials and records the login (domain concern); JWT issuance itself happens in `LoginView` via `djangorestframework-simplejwt`, kept out of the use case since token generation is a framework detail, not a business rule.
- **Soft delete**: `DeleteUser` sets `is_active = False`, never a hard delete — matches the interface's own docstring, since user records are referenced by historical bookings/attendance elsewhere in the system.

## How this connects to the existing frontend

Nothing in `shared/services/` (the `api_url.js` → `httpClient.js` →
`handlers/` layer) needs to change to eventually point here instead of the
mock. `shared/services/test/` — the fs-backed JSON mock — **still powers
the working Dashboard/Schedule/Bookings/Waitlist/Attendance/Instructors
screens right now** and hasn't been touched. This Django backend is a
separate, parallel foundation for real user accounts; wiring the frontend
to it instead of the mock is a matter of pointing `api_url.js`'s `BASE`
constant at this server once it's confirmed working — not a rewrite.
