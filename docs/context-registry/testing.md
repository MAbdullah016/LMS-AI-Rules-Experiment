# Testing

## Rules

### Layers

| Layer | When | Command family |
|-------|------|----------------|
| Unit (TS) | handlers, validation rules, utils | `ng test` per `.cursor` Stack config `unit_test` |
| Unit (Django) | use cases, views | `manage.py test` |
| Typecheck / build | Angular app compile | `ng build` per `typecheck` |
| Feature check | After `/run-task` for UI tasks | Saved **screen script** under `e2e_dir` (Playwright) — see below |
| E2E suite | Phase 6 | `e2e_test` — Playwright under `apps/e2e` (Stack config `e2e_test` + `e2e_dir`) |

### Angular unit tests

- **`angular.json` must define a `test` target** for `{app}` before `/feature-check` relies on `unit_test`. If missing, wire Karma/Jasmine in-task and record command here.
- Prefer testing handlers and pure validation without `TestBed` when possible.

### Screen script shape (for `/feature-check`)

When Playwright is wired, save under `apps/e2e/tests/{app}/screens/{screen-id}.spec.ts`:

- One file per screen task graded.
- Uses `scenario_test` command with `{app}` and `{file}`.
- Covers happy path + spec-listed states; delete **injected failure** probes after run.

### E2E deferral

- **`apps/e2e`** — Playwright config at `apps/e2e/playwright.config.ts`.
- **Browsers (once per machine)** — Before `/run-e2e` or local Playwright, run `npx playwright install` or `npx playwright install chromium` if tests fail with “Executable doesn't exist”.
- Restart **`npm run mock-api`** after pulling handler changes on port 3000 (stale process returns `NOT_FOUND` for new routes).
- Feature-check `scenario_test` starts mock + `ng serve` when ports are free; reuse existing servers when already listening.

### Regression

- Do not commit injected-failure tests kept only to prove checker wiring.
- API throwaway probes: delete after pass.

## In code

- Until `angular.json` has a `test` target: colocated `*.spec.ts` for handlers run with `npx tsx --test <path>`; exclude `**/*.spec.ts` from `apps/student-portal/tsconfig.app.json`.