# shared/services/test — the temporary backend

Plays the role of the real backend until it exists. **Server-side only** (Node `fs`):
nothing in `shared/services/` outside this folder may import it, and no Angular code may either.

```
npm run mock-api        # http://localhost:3000, serves /api/v1/*
npm run student:dev     # mock-api + Angular dev server (proxies /api -> :3000)
```

Request path: page → `handlers/*` → `request/httpClient` (real `fetch`) → Angular proxy →
`scripts/mock-server.ts` → `testRouter.dispatch()` → `handlers/*.handlers.ts` → `backend/*.json`.

## Auth
Tokens are fake but structured: `mock.jwt.access.<applicant|user>.<id>.<stamp>` (refresh likewise). Nothing is signed;
`testRouter` only checks that a protected route has a well-formed access token and exposes who it belongs to as `ctx.auth`.
Applicant routes use `/applicants/...` and act on the token's applicant; a staff token gets 403, no token gets 401.
Only `POST /applicants/` (registration), login, refresh, logout and forgot-password are public. Forgot-password answers with the same message whether or not the account exists; the test API cannot send email, so it only logs the request.

## Data store: `<repo>/backend/*.json` (or `$LMS_BACKEND_DIR`)

The backend folder belongs to the backend team. A missing file reads as empty; writes create it.

| File | Shape | Used by |
|---|---|---|
| `applicants.json` | `{ "applicants": ApplicantRecord[] }` (see `applicantStore.ts`) | register, eligibility, assessment, placement, enrol |
| `assessment-questions.json` | `{ "questions": TnaQuestion[] }` — optional; built-in placeholder questions otherwise | assessment |
| `users.json` | `{ "users": [{ user_id, name, role, email, cnic?, password, status?, first_login? }] }` — if absent, two DEV-ONLY accounts are used (see root README) | auth (sign-in, forgot password) |
| `password-resets.json` | `{ "resets": [{ token, user_id, expires_at, used }] }` — one-time reset links (1 hour); created by forgot-password | auth |
| `activity.json` | `{ "activity": [...] }` — written on every mutation | all |

To try the "not eligible" path, set `"eligible": false` (and optionally `"ineligible_reason"`) on an applicant.

## Placeholders to replace with real logic
- eligibility: every valid, non-duplicate registration is eligible
- placement: everyone gets `PLACEMENT_SEED`

## Staff / admin endpoints
- `GET /admin/home/?period=this_week|last_month|last_quarter` (ADMIN): `{ organisation, period, range, new_students_registered, classes_scheduled, class_schedule[] }`. New students = applications registered in the window (real data). Classes come from `backend/classes.json` (`{ "classes": [...] }`) or a placeholder schedule generated around today.
- `GET /staff/courses/{course_id}/outline/?view=staff|student|honor[&student_id=]` (ADMIN, INSTRUCTOR): the course as that perspective sees it. `staff` and `honor` have no progress; `student` needs a LEARNER's `student_id` and shows that learner's progress.
- `GET /staff/courses/{course_id}/students/` (ADMIN, INSTRUCTOR): learners to choose from in "Specific student".
- Learners calling these get 403; staff calling `/learners/*` get 403.
- Dev accounts also include an instructor and two more learners (see root README).

## What the Django backend must match (so the frontend does not change)
- Paths under `/api/v1/` with trailing slashes; JSON in snake_case. Success = 2xx with the data as the body (the handlers wrap it).
- Applicant id fields are named `applicant_id`, `enrolment_id`, `user_id` (not `id`).
- Forgot password: `POST /auth/forgot-password/` with `{ identifier }`, always the same 200 `{ message }` (the test API adds a `dev_reset_link` path so the link can be followed without email — the real backend must not); the backend emails a link to `/reset-password?token=<one-time token>`. Reset: `POST /auth/reset-password/` with `{ token, new_password }` -> 200 `{ message }`, or 400 `INVALID_RESET_TOKEN` (unknown / used / expired), or 422 with `field_errors.new_password`. Tokens are single-use and a newer request replaces older links. Password policy (placeholder): 8+ characters with a letter and a number, in `validation/rules/password.rules.ts`. Login's `user` may carry `first_login` (default true) — it decides whether the learner sees the orientation.
- Create password: `POST /applicants/password/` with `{ password }` (applicant token). Only an ENROLLED applicant (409 `NOT_ENROLLED` otherwise); creates the learner account (name from the application, Email and/or CNIC to sign in, `first_login: true`); 409 `ACCOUNT_EXISTS` if already created; 422 `field_errors.password` for a weak password.
- The application's status is the field `application_status` (REGISTERED, ELIGIBLE, NOT_ELIGIBLE, ASSESSED, PLACED, ENROLLED, WAITLISTED). It is returned by registration, by the eligibility call and by submitting the assessment; the enrolment call returns the enrolment's own `status` (ENROLLED or WAITLISTED), which the UI shows as the application status. The UI shows it on every application page.
- Registration returns `{ applicant_id, status, access, refresh, expires_in }`; login returns `{ access, refresh, expires_in, user: { user_id, name, role } }`; refresh returns `{ access, expires_in }`.
- Errors: ideally `{ code, message, field_errors? }` (codes in `utils/constants` `ERROR_CODES`, e.g. `DUPLICATE_CNIC`). Stock DRF `{detail}`, `{message}` and `{field: [msgs]}` bodies are also understood, but without `code` the UI cannot tell a duplicate CNIC from any other 409.
- `/applicants/*` must resolve the applicant from the token and reject non-applicant tokens (403).
- Point the dev proxy (`apps/student-portal/proxy.conf.json`) at Django instead of `:3000`.
