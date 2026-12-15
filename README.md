# LMS Management Platform

One Angular workspace, three apps, one shared folder. Frontend only — no backend yet.

```
apps/
├── student-portal/     ← built: Sign in, Forgot password, Apply flow (Register, Eligibility,
│                         Needs assessment, Placement, Enrol), Learner orientation (4 pages)
├── admin-portal/       ← built: M1 Home (sidebar, dashboard, calendar) + staff course view with the view switcher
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

Path aliases: `@lms/ui`, `@lms/types`, `@lms/utils`, `@lms/validation`, `@lms/config`, `@lms/api`, `@lms/services`, `@lms/features`.
See `shared/README.md` for how the layers fit together.

## Cursor / ai-rules

Shared agent commands and skills: `ai-rules` submodule + `.cursor` → `ai-rules/dotcursor`. After clone, `npm install` runs `ai-rules-sync/sync.sh` (needs **Git Bash** `bash` on PATH). See root `AGENTS.md`.

## Run
```bash
npm install
npm run dev:all      # test API + student portal (:4200) + admin portal (:4201)
npm run student:dev  # test API + student portal -> http://localhost:4200/apply/register
npm run admin:dev    # test API + admin portal  -> http://localhost:4201/sign-in
npm run mock-api     # test API only, on :3000 (data in ./backend/*.json). Restarts itself when code changes.
npm run student      # student portal only (the pages need the API, so use student:dev)
```

## Screens
See `docs/WALKTHROUGH.md` for a click-by-click tour of every page.

| Route | Screen |
|---|---|
| `/` → `/apply/register` → `eligibility` → `needs-assessment` → `placement` → `enrol` → `create-password` | Application — the entry point; needs no account. Header shows "Applicant". |
| `/sign-in`, `/forgot-password`, `/reset-password?token=…` | Sign in (Email or CNIC), Forgot password, Reset password. After creating a password the applicant lands on Sign in. |
| `/orientation/overview` → `how-to-learn` → `support` → `start` | Learner orientation (first login) |
| `/courses`, `/courses/:courseId` | My Courses (certificate states L1 / L1b), Course outline with tabs and sidebar (L2) |
| **admin-portal** `/home` | M1 Admin home: period pills, counts, class schedule, calendar, sidebar navigation |
| **admin-portal** `/courses/:courseId` | The course as staff see it, with the Multi-Role Course View Switcher (Staff / Specific student / Honor user) |

Sign-in is shared by every portal; each portal sends each role to its own home, and a role that belongs to another portal is pointed there.
Dev sign-in (test API only, used while `backend/users.json` does not exist): learner `learner@example.com` / `Learner@123` (also `bilal@example.com`, `hira@example.com` / `Learner@123`), administrator `admin@example.com` / `Admin@123`, instructor `instructor@example.com` / `Instructor@123` (instructor portal not built yet).
The test API cannot send email: when you use Forgot password, the reset link is printed in the `mock-api` terminal.

## Theme
White background, black ink. UI specs come from `ui.txt`: `.boton-elegante` button,
`.input` field, Stepper (vertical, sidebar), collapsible radios with black outer / white inner on hover.
