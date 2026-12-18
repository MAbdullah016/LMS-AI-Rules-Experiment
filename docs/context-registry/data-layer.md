# Data layer

## Rules

- Pages call **`shared/services/handlers`** only; handlers use `request/httpClient` and return **Envelope** types from `@lms/api`.
- Endpoint paths live in **`shared/services/api_url.ts`** (single catalog).
- **`shared/services/test/`** is server-only — never import from Angular app code; `services/index.ts` must not re-export it.
- **Mock-first dev:** proxy sends `/api/v1` to test API (`npm run mock-api`); fixtures in repo-root `backend/*.json`.
- **Django API:** authoritative for production-shaped modules under `apps/backend/`; do not duplicate contract shapes in handlers without updating `shared/api` types.
- Validation logic shared with test API lives in **`shared/validation/rules`** and **`schemas`** (framework-free).
- Wire JSON uses **snake_case**; map to camelCase at handler or form boundary.

## In code

- **`GET /api/v1/learners/me/courses/`** — `API_URL.LEARNERS.MY_COURSES`, `getMyCourses()` → `Envelope<MyCoursesListResponse>`; mock route `learnerCourses.handlers.ts` scopes rows to bearer `user` id.