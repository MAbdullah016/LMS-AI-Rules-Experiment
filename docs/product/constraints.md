# Product constraints

Practice repo for LMS Management Platform agent workflow. Bootstrap reflects **two execution tracks** that coexist today.

## Must match (scaffold-affecting)

- **Frontend:** Angular 20, single workspace (`angular.json`), npm (not pnpm). Three portal apps under `apps/`; only `student-portal` and `admin-portal` are actively built.
- **Shared code:** `shared/` with path aliases `@lms/*` — not a `packages/` workspace layout.
- **Mock-first dev (primary for UI work today):** `npm run mock-api` (Node/TSX on `:3000`) + dev proxies on portals. Handlers in `shared/services/test/`; persistence in `backend/*.json`. Student apply/register and related flows use this path.
- **Django backend (parallel foundation):** `apps/backend/` — Clean Architecture Django apps. **Users module** is documented in `docs/architecture/users-architecture.md`; setup and test status in `apps/backend/README.md`. Not the default target for current Angular dev proxies until explicitly wired.
- **Testing gates:** Angular typecheck via `ng build {app} --configuration=development`; Node unit tests via `tsx --test`; Playwright under `apps/e2e/`; Django users use cases via `unittest` under `apps/backend/users/tests/`.
- **Delivery:** Screen specs under `docs/screens/` (stubs at bootstrap); tasks under `docs/tasks/` (existing docs preserved).

## Sources

| Path | Used for bootstrap? | Notes |
|------|---------------------|--------|
| `README.md` | yes | Run scripts, portals, routes overview |
| `shared/README.md` | yes | Layering, envelope, mock flow |
| `apps/backend/README.md` | yes | Django run/test split, directory map |
| `docs/architecture/users-architecture.md` | yes | Authoritative **Users** module architecture |
| `docs/WALKTHROUGH.md` | partial | Orientation only; not registry **In code** |
| `docs/tasks/student/A01-tasks.md` | yes (A-01 ingest) | R-A01 traceability + QA; not normative Rules |
| `docs/product/A-01-functional-reconstruction.md` | yes | Retrospective A-01 only — not approved spec |
| `docs/WALKTHROUGH.md` | yes (A-01 ingest) | Register flow orientation |
| `docs/README.md` | yes | Extended with registry pointer |

## Conflicts to resolve in later phases

- Root `README.md` still says “frontend only — no backend yet” while `apps/backend/` exists — registry treats **dual track** as truth; README may be updated when product owners align marketing copy.
- `apps/backend/README.md` informal use-case names vs file names (`put_user.py`, etc.) — architecture doc uses actual module names.