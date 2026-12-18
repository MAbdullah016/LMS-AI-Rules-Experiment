# Product constraints (bootstrap)

## Must match

- **Product:** LMS Management Platform (Pearson Skilling Suite) — learner apply flow, orientation, future admin/instructor portals.
- **Frontends:** Angular 20 workspace; apps under `apps/{student,admin,instructor}-portal`; shared code under `shared/` with `@lms/*` path aliases (not npm workspaces).
- **Dev API (agent / local):** Node mock — `npm run mock-api` (`scripts/mock-server.ts`), JSON fixtures under repo-root `backend/*.json`; student dev via proxy (`npm run student:dev`).
- **Production API (in progress):** Django under `apps/backend/` — DDD-style modules, SQLite default, `REPOSITORY_BACKEND` DJANGO | MEMORY.
- **Auth:** JWT (access + refresh); applicant register returns tokens; interceptors on Angular side (`shared/services/request`).
- **Wire casing:** API snake_case; register form camelCase mapped in handlers.
- **UI:** White/black theme; visual patterns in repo-root `ui.txt`.
- **Agent bundle:** `ai-rules` submodule + `.cursor` → `ai-rules/dotcursor` (already adopted on `secondary`).
- **E2E:** **Deferred** — add `apps/e2e` (Playwright) before `/run-e2e`; Stack config holds planned commands.
- **Unit tests:** Karma/`ng test` targets **not fully wired** in `angular.json`; Django `manage.py test` for backend tasks. Confirm in `testing.md` before red/green gates.

## Sources

| Path | Used for bootstrap? |
|------|---------------------|
| `README.md` | yes — apps, run commands, routes summary |
| `docs/WALKTHROUGH.md` | yes — flows, dev accounts |
| `shared/README.md` | yes — layers, envelope, auth |
| `ui.txt` | yes — presentation tokens |
| `apps/backend/**` | yes — stack facts only (Django, repos); no screen ingest |
| `docs/specifications/specifications.md` | yes — Phase 0 ingest (L-01 My Courses) |
| `docs/specifications/course-catalog.md` | yes — Phase 0 ingest (C-01 / A-01) |
| `docs/screens/**` | partial — drafts from ingest |
| `docs/tasks/**` | no — Phase 2+ |