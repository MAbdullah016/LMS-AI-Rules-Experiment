# shared

Everything the three apps (student / admin / instructor portal) have in common. Same layering as the
fitness-wellness reference, written in TypeScript for Angular.

```
shared/
├── api/          what shape is it?     envelope contract + request/response models (types only)
├── config/       environments, feature flags
├── services/
│   ├── api_url.ts      WHERE a request goes (every endpoint, one file)
│   ├── request/        HOW: httpClient (fetch), tokenStore, authInterceptor, errorHandler
│   ├── handlers/       WHAT: one function per action -> Envelope<T> (what pages call)
│   └── test/           the temporary backend (Node only, never bundled) — see test/README.md
├── features/     pages + shells every portal shares: sign-in / forgot / reset, session-aware header, course pages and the view switcher.
│                 Each app provides LMS_APP_CONFIG (where each role lands); everything else is common.
├── types/        domain entities, one folder each (applicant, eligibility, assessment, placement, enrolment, user)
├── utils/        constants, date, time, formatting, helpers, error-handling, validation primitives
├── validation/   rules/ + schemas/ (framework-free, also run by the test API) and angular/ (form validators)
└── ui/           Angular components and design tokens (incl. the header with its Help / user dropdowns, sidebar layout, stepper)
```

## Request flow
```
page -> services/handlers/* -> request/httpClient (real fetch) -> /api/v1/... -> [dev proxy] -> test API  (later: the real backend)
                                          |
                                  errorHandler.toEnvelope() -> { status: 'success', data } | { status: 'error', code, message }
```
Pages only ever see the envelope, never HTTP status codes.

## Rules
- `services/test/` is **server-only**. `services/index.ts` (the `@lms/services` alias) deliberately does not export it.
- `validation/rules` and `validation/schemas` must stay framework-free (the Node test API imports them).
  Angular code goes in `validation/angular`.
- Wire shapes are snake_case (like the backend); the Register page's form model is camelCase and is mapped in `applicantHandler`.

## Aliases
`@lms/ui` `@lms/types` `@lms/utils` `@lms/validation` `@lms/config` `@lms/api` `@lms/services`

## Auth (JWT, same scheme as the fitness-wellness platform)
- Registration is the only public apply call. It returns `{ applicant_id, status, access, refresh, expires_in }`;
  `applicantHandler.registerApplicant()` stores the pair in `tokenStore`.
- `request/authInterceptor` then sends `Authorization: Bearer <access>` on every other call and refreshes an expired
  access token itself.
- Applicant routes are `/api/v1/applicants/...`: the applicant is whoever the token belongs to, so there is no id in
  the URL to guess. Questions and every other apply route need the token too.

## Status
The five apply pages (Register, Eligibility, Needs assessment, Placement, Enrol) call the handlers, so the whole flow runs
through `httpClient` -> `/api/v1` -> the test API. Route guards send a visitor without a session back to Register.
