# Data layer (Rules)

## Tracks

| Track | Entry | Used by |
|-------|--------|---------|
| **Mock (default dev)** | `npm run mock-api` → `shared/services/test/` | Angular portals via proxy to `:3000` |
| **Django** | `apps/backend/` (`manage.py runserver`) | Parallel; Users REST at `/api/v1/users/` per architecture doc |

Frontends use `shared/services/request/httpClient` and **envelope** parsing only. Pages call **handlers** in `shared/services/handlers/`, not fetch directly.

## Import rules

- `shared/services/handlers/` may use `api_url`, `request/`, types, validation.
- `shared/services/test/` is **server-only** — not exported from `@lms/services` barrel.
- UI (`shared/ui`, apps) imports handlers and types; **not** `shared/services/test/`.
- Django apps do not import Angular code; contract alignment is via shared URL paths and envelope shape documented in screen specs.

## Mock routing

`scripts/mock-server.ts` → `testRouter.dispatch()` → `handlers/*.handlers.ts` → optional `backend/*.json` persistence.

## In code

- Apply registration mock: `POST /api/v1/register/applicant/` (and legacy alias `/api/v1/applicants/`) in `shared/services/test/handlers/applicants.handlers.ts`.
- Proxies: `apps/student-portal/proxy.conf.json`, `apps/admin-portal/proxy.conf.json` → mock API.