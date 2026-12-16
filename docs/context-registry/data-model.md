# Data model (Rules)

Domain entities live under `shared/types/` (one folder per aggregate). Request/response **wire shapes** live in `shared/api/` (types only).

## Conventions

- JSON/API fields: **snake_case** on the wire.
- Angular form models may use camelCase; map in handlers (e.g. register applicant).
- Errors use envelope `code` + `message`; field errors when specified in screen contracts.
- **`eligible` (boolean)** and **`application_status`** on eligibility read are separate wire fields (`shared/types/eligibility/eligibility.types.ts`) — do not collapse in persistence without product approval.

## Major aggregates (orientation)

| Area | Types location | Notes |
|------|----------------|--------|
| Applicant / register | `shared/types/applicant/`, `shared/api/.../register-applicant.*` | Apply flow entry |
| Eligibility read | `shared/types/eligibility/`, `shared/api/response-models/eligibility.response.ts` | GET outcome |
| User / session | `shared/types/user/` | Sign-in across portals |
| Assessment, placement, enrolment | under `shared/types/` | Later apply steps |

## Django Applicants ORM (target — DJ task track)

Planned under `apps/backend/applicants/models/applicant.py` (see [DJ-apply-applicants-tasks.md](../tasks/backend/DJ-apply-applicants-tasks.md)):

| Field / rule | Purpose |
|--------------|---------|
| `user` FK | **Nullable** until Create Password links User (ADR) |
| `full_name`, `email`, `mobile` | Applicant-only register profile (not Users at register) |
| `cnic`, `province`, `gender`, `is_person_with_disability`, `segment`, `heard_about` | Application fields (existing) |
| `application_status` | Lifecycle enum; **REGISTERED** at register; pass may stay **REGISTERED** while `eligible: true` on wire when decision exists |
| `ineligible_reason` | Failed outcome text when policy persists fail (**R-A02-07**); **no** write until eligibility policy approved |
| **Not without approval** | `eligible` DB column; `notified_via` persistence column |

Mock persistence: `backend/applicants.json` via `applicantStore` — unchanged default dev track.

Django `users.User` remains separate; not created at register in target lifecycle.

## In code

- Register wire: `RegisterApplicantRequest`, `RegisterApplicantResponse` — mock consumer complete per [A01-tasks.md](../tasks/student/A01-tasks.md).
- Django register response target: **`applicant_id` required**; **`user_id` omitted** (DJ **DJA01-4**, **DJINT-0**).
- Eligibility wire: `EligibilityResult` / `EligibilityResponse` — mock consumer complete per [A02-tasks.md](../tasks/student/A02-tasks.md); Django GET **blocked** pending **OD-1** / **DJA02-3**.