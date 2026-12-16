# Workflow

Cursor commands and phase prompts live under `.cursor/` (symlink to `ai-rules/dotcursor`). Preflight: `.cursor/prompts/_registry-contract.md`.

## Commands (product repo)

| Command | Purpose |
|---------|---------|
| `/run-ingest-spec` | Phase 0 — draft screen specs from functional input |
| `/run-requirements` | Phase 1 — EARS requirements on a spec |
| `/run-design` | Phase 1 — design sections on a spec |
| `/run-split` | Phase 1 — split large specs |
| `/run-decompose` | Phase 2 — task list from spec |
| `/run-task` | Phase 3 — implement one task |
| `/feature-check` | Phase 3.5 — Playwright + API probes for a task |
| `/run-e2e` | Phase 6 — full E2E suite |

Bootstrap meta-doc: `.cursor/prompts/bootstrap-monorepo-and-agent-workflow.md` (one-time; already run for this repo).

## Stack config

Values are read by `/run-decompose`, `/run-task`, `/feature-check`, `/run-e2e`. Placeholders: `{pkg}`, `{app}`, `{file}`.

| Key | Value |
|-----|--------|
| `scope` | `@lms` |
| `unit_test` | `npx tsx --test {file}` |
| `typecheck` | `npx ng build {app} --configuration=development` |
| `app_test` | `npx ng build {app} --configuration=development` |
| `e2e_test` | `npm run e2e -- --project={app}` |
| `e2e_dir` | `apps/e2e` |
| `scenario_test` | `npm run e2e -- --project={app} {file}` |
| `modes` | `shared/**` → `tdd`; `apps/*-portal/**` → `ui` |
| `layers` | `shared-types` → `shared/types`, `shared/api`; `api-client` → `shared/services`; `mock-data` → `shared/services/test`, `backend/**`; `ui-*` → `shared/ui`, `shared/features`; `*-frontend` → `apps/student-portal`, `apps/admin-portal`, `apps/instructor-portal` |
| `thin_host_shell` | `no` |
| `dev_server` | `npm run student:dev` (student UI + mock API); admin: `npm run admin:dev` |
| `dev_smoke_port` | `4200` |

### `{app}` values

Angular project names from `angular.json`: `student-portal`, `admin-portal`. Playwright `project` names match (`apps/e2e/playwright.config.ts`).

### Named npm gates (feature-specific)

When a task documents a script, prefer it over generic `unit_test` — e.g. `npm run test:register-schema`, `npm run test:applicants-register`.

### Django backend (parallel track)

Users use-case unit tests (no HTTP):

`cd apps/backend && python -m unittest discover -s users/tests -v`

See `backend.md` and `apps/backend/README.md`.