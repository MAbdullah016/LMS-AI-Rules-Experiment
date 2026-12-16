# Roles and packages (tentative)

Maps agent workflow **layer roles** to this repo’s paths. Names in parentheses are the reference-monorepo vocabulary.

| Role | This repo | Consumers |
|------|-----------|-----------|
| `shared-types` (tentative) | `shared/types/`, `shared/api/` | validation, services, apps |
| `api-client` (tentative) | `shared/services/` (`handlers/`, `request/`) | features, app routes |
| `mock-data` (tentative) | `shared/services/test/`, `backend/*.json` | dev mock API only |
| `ui-*` (tentative) | `shared/ui/`, `shared/features/` | all portals |
| `student` frontend | `apps/student-portal/` | applicant / learner apply & courses |
| `admin` frontend | `apps/admin-portal/` | staff home, course views |
| `instructor` frontend | `apps/instructor-portal/` | not started |
| Backend (Django) | `apps/backend/users/`, `user_authentication/`, `user_role/`, `applicants/`, … | future real API; parallel to mock |

## Portals and roles

| User-facing role | Primary app | Notes |
|------------------|-------------|--------|
| Applicant (apply flow) | `student-portal` | Unauthenticated register; then applicant session |
| Learner | `student-portal` | Sign-in, orientation, courses |
| Administrator | `admin-portal` | M1 home, staff course view |
| Instructor | `instructor-portal` | placeholder |

Sign-in UI is shared (`shared/features/`); each portal configures post-login routes via `LMS_APP_CONFIG`.