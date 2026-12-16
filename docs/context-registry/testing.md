# Testing (Rules)

## Layers

| Layer | Where | Bar |
|-------|--------|-----|
| **Shared unit (Node)** | `shared/**/*.test.ts` | `npx tsx --test {file}` or named `npm run test:*` scripts |
| **Frontend typecheck** | `apps/*-portal/` | Stack `typecheck`: `npx ng build {app} --configuration=development` |
| **Django users unit** | `apps/backend/users/tests/unit/` | `cd apps/backend && python -m unittest discover -s users/tests -v` |
| **Feature check (UI)** | `apps/e2e/specs/` | Saved Playwright scripts per task |
| **E2E suite** | `apps/e2e/specs/` | Phase 6 — `npm run e2e -- --project={app}` |

No Karma/Jasmine app suite at bootstrap; `app_test` matches `ng build` for the target portal.

## Saved screen script shape (`/feature-check`)

- Path: `apps/e2e/specs/{role}/{Ref}-{slug}.spec.ts` (`role` = `student` \| `admin` \| `instructor`).
- Playwright `project` = `student-portal` or `admin-portal` (see `playwright.config.ts`).
- Stable `data-testid` or role selectors; no sleeps — use Playwright `expect`.
- API probes during feature-check: throwaway only; delete injected failures after run.
- Scenario command: Stack `scenario_test` — `npm run e2e -- --project={app} {file}`.

## Regression

Before marking a task `saved`, feature-check keeps tests that need no product-code change; drops probes.

## In code

- **A01-0:** `npm run test:register-schema`, `npm run test:applicants-register`; feature-check API exam `npm run test:a01-feature-check-api`.
- **A01-0 UI:** `apps/e2e/specs/student/A01-register.spec.ts` — `npm run e2e -- --project=student-portal apps/e2e/specs/student/A01-register.spec.ts`.
- **A02-0 API:** `npm run test:applicants-eligibility`, `npm run test:a02-eligibility-feature-check-api`.
- **A02-1 UI:** `apps/e2e/specs/student/A02-eligibility.spec.ts` — requires `npm run student:dev`; `npm run test:eligibility-reassessment` for reassessment gate unit checks.

## Dev smoke

UI tasks needing a running app: `npm run student:dev` (mock API + student on `:4200`) or `admin:dev` on `:4201` — see `workflow.md` `dev_server`.