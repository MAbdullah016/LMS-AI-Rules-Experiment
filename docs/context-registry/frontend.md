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

## Apply — Register (student-portal)

**Packages:** `student-portal`, `@lms/services`, `@lms/ui`, `@lms/utils`, `@lms/validation`
**Types:** `ApplicantRegistration`
**Exports:** `RegisterComponent`, `ApplyShellComponent`, `ApplyFlowService`
**Behavior:** Single-page reactive form; submit calls `registerApplicant`; server errors on controls or form alert; success sets `ApplyFlowService.applicationStatus` and navigates to eligibility.
**Validation:** Angular validators on form; server `field_errors` and duplicate codes mapped per control.
**Fixtures:** none in app — mock uses `backend/applicants.json`
**Updated:** 2026-12-16 (A-01 design)