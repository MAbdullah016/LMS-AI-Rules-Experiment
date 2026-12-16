# Frontend (Rules)

Angular 20 applications under `apps/*-portal/`. Shared UI and cross-portal features under `shared/ui/` and `shared/features/`.

## Structure

- Routes and feature components per app: `apps/{portal}/src/app/features/`.
- Apply flow uses `apply-shell` layout on student portal.
- Prefix: `lms` (see `angular.json`).

## Imports

- Prefer `@lms/ui`, `@lms/services`, `@lms/types`, `@lms/validation`, `@lms/config`.
- Pages use handlers; never import `shared/services/test/`.

## Typecheck gate

Primary gate: `npx ng build {app} --configuration=development` (`student-portal`, `admin-portal`). Verified against `angular.json` build targets.

## Theme

White background, black ink; component classes documented in product README (`ui.txt` reference).