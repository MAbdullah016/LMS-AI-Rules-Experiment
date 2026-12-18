# LMS Management Platform

One Angular workspace, three apps, one shared folder. Frontend only — no backend yet.

```
apps/
├── student-portal/     ← built: Sign in, Forgot password, Apply flow (Register, Eligibility,
│                         Needs assessment, Placement, Enrol), Learner orientation (4 pages)
├── admin-portal/       ← not started
└── instructor-portal/  ← not started

shared/
├── api/         ← envelope contract + request/response models (types only)
├── config/      ← environments, feature flags
├── services/    ← api_url, request/ (httpClient…), handlers/, test/ (temporary backend)
├── types/       ← domain entities
├── utils/       ← constants, date, time, formatting, helpers, error-handling
├── validation/  ← rules, schemas, angular form validators
└── ui/          ← button, back-button, input, radio-collapse, radio-group, banner, vertical stepper, header
```

Path aliases: `@lms/ui`, `@lms/types`, `@lms/utils`, `@lms/validation`, `@lms/config`, `@lms/api`, `@lms/services`.
See `shared/README.md` for how the layers fit together.

## Cursor / ai-rules

Shared agent commands and skills: `ai-rules` submodule + `.cursor` → `ai-rules/dotcursor`. After clone, `npm install` runs `ai-rules-sync/sync.sh` (needs **Git Bash** `bash` on PATH). See root `AGENTS.md`.

## Run
```bash
npm install
npm run student:dev  # test API + Angular together -> http://localhost:4200/apply/register
npm run mock-api     # test API only, on :3000 (data in ./backend/*.json). Restarts itself when code changes.
npm run student      # Angular only (the pages need the API, so use student:dev)
```

## Screens (student-portal)
See `docs/WALKTHROUGH.md` for a click-by-click tour of every page.

| Route | Screen |
|---|---|
| `/` → `/apply/register` → `eligibility` → `needs-assessment` → `placement` → `enrol` → `create-password` | Application — the entry point; needs no account. Header shows "Applicant". |
| `/sign-in`, `/forgot-password`, `/reset-password?token=…` | Sign in (Email or CNIC), Forgot password, Reset password. After creating a password the applicant lands on Sign in. |
| `/orientation/overview` → `how-to-learn` → `support` → `start` | Learner orientation (first login) |

Dev sign-in (test API only, used while `backend/users.json` does not exist): `learner@example.com` / `Learner@123`, `admin@example.com` / `Admin@123`.
The test API cannot send email: when you use Forgot password, the reset link is printed in the `mock-api` terminal.

## Theme
White background, black ink. UI specs come from `ui.txt`: `.boton-elegante` button,
`.input` field, Stepper (vertical, sidebar), collapsible radios with black outer / white inner on hover.
