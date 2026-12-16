# Data model (Rules)

Domain entities live under `shared/types/` (one folder per aggregate). Request/response **wire shapes** live in `shared/api/` (types only).

## Conventions

- JSON/API fields: **snake_case** on the wire.
- Angular form models may use camelCase; map in handlers (e.g. register applicant).
- Errors use envelope `code` + `message`; field errors when specified in screen contracts.

## Major aggregates (orientation)

| Area | Types location | Notes |
|------|----------------|--------|
| Applicant / register | `shared/types/applicant/`, `shared/api/.../register-applicant.*` | Apply flow entry |
| User / session | `shared/types/user/` | Sign-in across portals |
| Eligibility, assessment, placement, enrolment | under `shared/types/` | Later apply steps |

Django `users.User` and related ORM models are separate persistence for the backend track — see `docs/architecture/users-architecture.md`. Applicant profiles link via `apps/backend/applicants/` when Django is in use.

## In code

- Register: `RegisterApplicantRequest`, `RegisterApplicantResponse`, `ApplicantRegistration` referenced from A01 delivery tasks.