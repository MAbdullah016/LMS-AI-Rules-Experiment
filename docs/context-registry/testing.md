# Testing (Rules)

## Layers

| Layer | Where | Bar |
|-------|--------|-----|
| **Backend unit** | `apps/backend/**/tests/`, `pytest` | Use cases against in-memory repos; no Django in unit tests unless the task is integration |
| **Frontend typecheck** | `apps/*/tsconfig.app.json` | `typecheck` Stack command — no separate Karma suite yet |
| **Feature check (UI)** | `apps/e2e/specs/` | Saved Playwright scripts per task; shape below |
| **E2E suite** | `apps/e2e/specs/` | Phase 6 full run |

## Saved screen script shape (`/feature-check`)

- Path: `apps/e2e/specs/{role}/{Ref}-{slug}.spec.ts` (role = `student` \| `admin` \| `instructor`).
- One file per graded UI task; stable `data-testid` or role selectors; no sleeps — use Playwright `expect`.
- API checks during feature-check: throwaway probes only; delete injected failures after run.
- Scenario command: Stack `scenario_test` with `{app}` = Playwright project (`student-portal`, `admin-portal`).

## Regression

Before marking a task `saved`, feature-check keeps tests that need no product-code change; drops probes.

## In code

- **A01-0:** Node tests — `npm run test:register-schema`, `npm run test:applicants-register` (mock registration + validation).
- **A01-0 feature-check:** Playwright `apps/e2e/specs/student/A01-register.spec.ts` (`npm run e2e -- --project=student-portal {file}`); API exam `npm run test:a01-feature-check-api`.

## Dev smoke

When a UI task needs a running app, use `workflow.md` `dev_server` + mock API if handlers are called (`*-:dev` scripts).