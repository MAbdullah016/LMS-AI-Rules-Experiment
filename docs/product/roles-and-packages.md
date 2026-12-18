# Roles and packages (tentative)

Maps product roles to delivery packages. **(tentative)** until a screen’s requirements name the package.

| Role | Package / path | Notes |
|------|----------------|-------|
| Learner / applicant | `apps/student-portal` | Apply flow, orientation, sign-in — built; **My Courses (L-01)** shipped; **Course catalog (C-01)** draft ingested |
| Guest | `apps/student-portal` (browse) + `apps/backend` `courses` | Public published catalog — C-01; no account required |
| Administrator | `apps/admin-portal` + `apps/backend` `courses` | **Manage courses (A-01)** draft ingested; portal not started — API first OK |
| Instructor | `apps/instructor-portal` | Not started |
| Shared UI | `shared/ui` | Components, tokens, layout |
| Shared API types | `shared/api`, `shared/types` | Envelope + models |
| Client / handlers | `shared/services` | Handlers, httpClient; excludes `services/test` from app bundle |
| Mock / dev data | `shared/services/test`, `backend/*.json` | Node test API only |
| Real API | `apps/backend` | Django apps (users, applicants, auth, …) |

Do not create new `ui-*` npm packages or extra portals here; extend this table when Phase 1 names a screen.