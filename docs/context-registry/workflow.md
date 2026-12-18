# Workflow

Delivery phases 0–6 use Cursor commands and `.cursor/prompts/phase-*.md`. No `docs/prompts/`.

## Delivery commands

| Command | Phase | Purpose |
|---------|-------|---------|
| `/run-ingest-spec` | 0 | Ingest functional spec → screen drafts, inventory |
| `/run-requirements` | 1 | EARS requirements on a screen spec |
| `/run-split` | 1 | Split decision for large screens |
| `/run-design` | 1 | Design / contracts section |
| `/run-decompose` | 2 | Tasks file from spec |
| `/run-task` | 3–5 | Build one task (reconcile + build + review handoff) |
| `/feature-check` | after task | Scenario grading for checked task |
| `/run-e2e` | 6 | Suite + ticket verification (requires Playwright wired) |

Skills (slash by name): `/adopt-ai-rules`, `/commit-push`, `/feature-check`, `/review-pack`, etc. See `.cursor/skills/`.

## Stack config

Keys match `.cursor/prompts/_registry-contract.md`. Placeholders `{app}` = Angular project name (`student-portal`, `admin-portal`, `instructor-portal`); `{file}` = path relative to repo root unless noted.

| Key | Value |
|-----|--------|
| `scope` | `@lms` |
| `unit_test` | Front: `npx ng test {app} --watch=false --browsers=ChromeHeadless` — **requires** `test` architect target in `angular.json`. Back: `cd apps/backend && python manage.py test {file}` |
| `typecheck` | `npx ng build {app}` |
| `app_test` | `npx ng test {app} --watch=false --browsers=ChromeHeadless` |
| `e2e_dir` | `apps/e2e` (**planned** — create before `/run-e2e`) |
| `e2e_test` | `npx playwright test --config apps/e2e/playwright.config.ts --project={app}` |
| `scenario_test` | `npx playwright test --config apps/e2e/playwright.config.ts --project={app} {file}` |
| `modes` | `shared/api, shared/types, shared/validation, shared/utils, shared/services → tdd` (exclude `services/test` from app imports); `shared/ui → ui`; `apps/*-portal → ui`; `apps/backend → tdd` |
| `layers` | `shared-types → shared/api, shared/types`; `api-client → shared/services`; `mock-data → shared/services/test, backend`; `ui-* → shared/ui`; `*-frontend → apps/*-portal` |
| `thin_host_shell` | `no` |
| `dev_server` | `npm run student` when `{app}` is `student-portal`; extend mapping when admin/instructor scripts stabilize |
| `dev_smoke_port` | `4200` |

### App name → npm script (dev)

| `{app}` | Dev script |
|---------|------------|
| `student-portal` | `npm run student` or `npm run student:dev` (with mock API) |

## Prompt paths

- Bootstrap (once): `.cursor/prompts/bootstrap-monorepo-and-agent-workflow.md`
- Phases: `.cursor/prompts/phase-0-spec-ingest.md` … `phase-6-e2e.md`
- Task loop: `.cursor/prompts/phase-3-5-orchestrator.md`, `_task-loop-common.md`