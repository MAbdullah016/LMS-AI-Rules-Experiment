# Terminology

| Term | Meaning |
|------|---------|
| **Portal** | Angular app: `student-portal`, `admin-portal`, or `instructor-portal`. |
| **Applicant** | User in the apply flow before / during admission; may register without an existing account. |
| **Learner** | Signed-in student using courses and orientation. |
| **Envelope** | API response shape `{ status: 'success', data }` or `{ status: 'error', code, message }` — pages never depend on raw HTTP codes. |
| **Mock API** | `scripts/mock-server.ts` on port 3000; routes implemented in `shared/services/test/handlers/`. |
| **Handler** | Function in `shared/services/handlers/` that pages call; uses `httpClient` toward `/api/v1/...`. |
| **Dual track** | Frontend dev against mock API vs Django `apps/backend/` — both documented; mock is default for current Angular proxies. |
| **Users module** | Django app `apps/backend/users/` — identity/profile CRUD and custom `AUTH_USER_MODEL`; see `docs/architecture/users-architecture.md`. |
| **Screen ref** | Delivery id such as `A-01` — specs live under `docs/screens/{role}/`. |
| **Feature check** | Playwright saved script per UI task; see `testing.md`. |