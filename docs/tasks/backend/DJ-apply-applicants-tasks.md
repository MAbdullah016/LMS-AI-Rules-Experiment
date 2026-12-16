# DJ — Django Applicants apply track

**Parallel track** for student **A-01** Register and **A-02** Eligibility against Django. Does **not** replace or edit mock delivery in [docs/tasks/student/A01-tasks.md](../student/A01-tasks.md) or [docs/tasks/student/A02-tasks.md](../student/A02-tasks.md).

**Specs (unchanged):** [docs/screens/student/A-01-register.md](../../screens/student/A-01-register.md) · [docs/screens/student/A-02-eligibility.md](../../screens/student/A-02-eligibility.md)

**ADR:** [docs/architecture/adr-applicant-lifecycle-user-after-eligibility.md](../../architecture/adr-applicant-lifecycle-user-after-eligibility.md)

**Architecture:** No separate `registration` Django app. **Applicants** owns register, eligibility, and application lifecycle. **User Authentication** owns applicant token issuance/verification (separate from user login). **Users** is not involved until Create Password (A-03 — out of scope here).

**Approved identity:** JWT access tokens carry explicit **`applicant_id`** claim; never `user_id = applicant_id`. Register **201** includes **`applicant_id`**; **`user_id` omitted** (no fake User id).

**Eligibility pass (when a decision exists):** `eligible: true`, `application_status: REGISTERED`. Do **not** infer pass from `REGISTERED` alone.

## Code fit

~~~mermaid
flowchart LR
  subgraph django["apps/backend"]
    cln["DJCLN-0 · config cleanup"]
    app_mod["applicants · register + eligibility use cases"]
    auth["user_authentication · applicant JWT"]
  end
  subgraph angular["shared + student-portal"]
    int["DJINT · env/proxy + tokenStore/applicant_id"]
  end
  mock["mock-data · unchanged · default dev"]
  cln --> app_mod
  auth --> app_mod
  app_mod --> int
  mock -.->|default| angular
  app_mod -.->|optional| int
~~~

Historical `apps/backend/registration/` in git stays **in the repository** (not installed at runtime); validation logic is **ported** in **DJA01-1**; **DJA01-5** confirms runtime-only retirement without deleting historical sources.

## Execution DAG

```text
DJCLN-0
    ├──► DJA01-1 ──► DJA01-3 ──► DJA01-4 ──► DJA01-5 ──► DJA01-6
    │         (DJA01-5: runtime retirement; git history retained)
DJA01-0 ──┘              ▲
DJA01-2 ─────────────────┘

DJA02-0 ──► DJA02-1
DJA02-2  BLOCKED_PENDING_DECISION (policy / evaluation)
DJA02-3  BLOCKED_PENDING_DECISION (GET contract — undecided applicant)
DJA02-4  (after DJA02-3 unblocked)

DJA01-4 ──► DJINT-0, DJINT-1
DJINT-2   (after DJINT-0,1; full eligibility after DJA02-3)
```

## Tasks

- [ ] ### DJCLN-0 — config: remove obsolete Registration wiring (backend must boot)

**Objective:** `manage.py check` passes without a `registration` Django app on `INSTALLED_APPS` or in DI.

**Files:** `apps/backend/config/settings/base.py` · `apps/backend/config/urls.py` · `apps/backend/repo_configuration/config.py` · `apps/backend/activity/activity_manager/activity_constants.py`

**Requirements:** Engineering gate (enables Django work).

**Dependencies:** None.

**Acceptance:** No `import registration` in runtime config/DI; no `include("registration.urls")`; `python manage.py check` succeeds. Git may retain `apps/backend/registration/**` as archival (**DJA01-5**).

**Tests:** `manage.py check`; import `repo_configuration.config`.

**Out of scope:** Register HTTP; porting validation (**DJA01-1**). Deleting git `registration/` tree (**DJA01-5** retains sources).

Try: Run `manage.py check` after edits. See: clean import graph with `applicants` still installed. Contract: backend boots without Registration module.

---

- [ ] ### DJA01-0 — applicants: schema profile fields + nullable User FK

ADR §4.3 · **R-A01-08** (Django persistence) · ~ `apps/backend/applicants/models/applicant.py` · `apps/backend/applicants/migrations/0005_*.py` · deps ← DJCLN-0

Try: Apply migration on dev DB. See: `user` null=True blank=True; `full_name`, `email` (unique), `mobile` optional; `application_status` default `REGISTERED`. Contract: Applicant-only row at register without User.

**Acceptance:** Migration applies; no Users row required for new applicants.

**Tests:** Migration smoke.

**Out of scope:** `ineligible_reason` (**DJA02-0**); HTTP.

---

- [ ] ### DJA01-1 — applicants: port register validation from git Registration entity

**R-A01-06** · ~ `apps/backend/applicants/domain/entities/applicant.py` · `apps/backend/applicants/infrastructure/error_list/applicant_error_list.py` · `apps/backend/applicants/domain/application/interfaces/applicant_data.py` · `apps/backend/applicants/domain/application/usecases/boundaries/applicant_boundaries.py` · `register_applicant_boundaries.py` (new) · source reference `HEAD:apps/backend/registration/domain/entities/registration.py` · deps ← DJCLN-0 (parallel DJA01-0)

Try: Construct ApplicantEntity with register field set. See: same validation intent as historical Registration entity; duplicates map to error constants for mock-aligned HTTP. Contract: entity validation without importing `registration` package.

**Acceptance:** Document any git rules **not** ported and why. `user_id=None` valid on register path.

**Tests:** `applicants/tests/unit/test_applicant_entity.py` (extend) · `test_register_applicant_entity.py` (new).

**Out of scope:** HTTP; tokens.

---

- [ ] ### DJA01-2 — user_authentication: applicant token lifecycle (separate from user tokens)

ADR §6 pre-login principal · supports **R-A01-08** session · ~ `apps/backend/user_authentication/infrastructure/repository/djangodb/user_authentication.py` · `.../memory/user_authentication.py` · `domain/application/usecases/issue_applicant_tokens.py` (new) · `verify_applicant_access_token.py` (new) · applicant refresh use case or documented deferral · deps ← DJCLN-0

Try: Issue applicant access token after register (manual/script once view exists). See: claims include **`applicant_id`** and token-type/purpose distinct from user tokens; user login/refresh endpoints **reject** applicant tokens; applicant verify **rejects** user access and user refresh tokens. Contract: **never** reuse `RefreshAccessTokenUseCase` / user refresh for applicant sessions.

**Applicant refresh:** Implement **applicant-scoped** refresh (separate rotation/revocation) if existing infrastructure safely supports it; otherwise document technical limitation and required product decision in task closeout and `docs/context-registry/auth.md`. **Never** accept user refresh tokens as applicant tokens.

**Acceptance:** Explicit claim schema documented; cross-rejection tests green or deferral documented with approved interim.

**Tests:** `user_authentication/tests/unit/test_issue_applicant_tokens.py` · `test_verify_applicant_access_token.py` · isolation tests (applicant token on user endpoints).

**Out of scope:** Register view; eligibility; A-03 password.

---

- [ ] ### DJA01-3 — applicants: RegisterApplicantUseCase (Applicant only, no User)

**R-A01-05,R-A01-06,R-A01-08** · ~ `apps/backend/applicants/domain/application/usecases/register_applicant.py` · `apps/backend/applicants/operations/applicant.py` · `apps/backend/applicants/infrastructure/repository/djangodb/applicant.py` · `.../memory/applicant.py` (`get_by_email`, `get_by_mobile`) · deps ← DJA01-0, DJA01-1

Try: Register via use case with memory repo. See: one Applicant row, `user_id=NULL`, `application_status=REGISTERED`; duplicate CNIC/email/mobile raise domain errors. Contract: no `UserOperations` / `CreateUserUseCase`.

**Acceptance:** `@transaction.atomic` on register path; rollback on failure.

**Tests:** `applicants/tests/unit/test_register_applicant.py`.

**Out of scope:** JWT (**DJA01-2** via view).

---

- [ ] ### DJA01-4 — applicants: HTTP POST /api/v1/register/applicant/

**R-A01-03,R-A01-04,R-A01-05,R-A01-06,R-A01-08** · ~ `apps/backend/applicants/urls.py` · `apps/backend/applicants/views/register_applicant.py` · `apps/backend/applicants/serializers/register_applicant.py` · `common/exceptions/exception_handler.py` (or view mapping) · deps ← DJA01-3, DJA01-2

Try: POST valid body to `/api/v1/register/applicant/`. See: **201** with `applicant_id`, `application_status`, `access`, `refresh`, `expires_in`; **`user_id` omitted**; access token carries `applicant_id`; wire `disability` → `is_person_with_disability` in serializer; **409/422** + `DUPLICATE_*` / `VALIDATION_FAILED` aligned with [A-01-register.md](../../screens/student/A-01-register.md) § API contracts. Contract: `RegisterApplicantRequest` / response without fake User id.

**Acceptance:** Activity logged under **APPLICANTS** module (not REGISTRATION).

**Tests:** `applicants/tests/` API/integration — mock QA-08–13 analogues (assert no `user_id` in body).

**Out of scope:** Mock handlers; **DJINT** TypeScript (**DJINT-0**).

---

- [ ] ### DJA01-5 — engineering: registration module runtime-retired (historical sources retained)

Engineering · confirm **DJCLN-0** wiring removed; applicants owns live register · deps ← DJA01-4, DJA01-1

Try: Grep `INSTALLED_APPS` / `urls` / `repo_configuration` for live `registration` imports. See: **no runtime** use of `registration` package; **`apps/backend/registration/**` remains in git** as historical reference (do not delete sources in this track unless a future explicit cleanup is approved). Register **201** only via applicants.

**Acceptance:** `manage.py check`; register smoke test; document in closeout that git `registration/` is archival only.

**Out of scope:** Deleting historical Registration code from the repository; ADR §9 editorial (**OD-8**).

---

- [ ] ### DJA01-6 — verification gate: Django register tests documented

**R-A01-06,R-A01-08** · ~ `docs/context-registry/testing.md` · optional root `package.json` script when tests exist · deps ← DJA01-5

Try: Run documented unittest/API command. See: green on MEMORY backend. Contract: traceability to DJ QA-08–13.

**Out of scope:** Django Playwright E2E.

---

- [ ] ### DJA02-0 — applicants: eligibility fail persistence field (`ineligible_reason` only)

**R-A02-07,R-A02-08** (when fail outcome persisted) · ADR fail persisted · ~ `apps/backend/applicants/models/applicant.py` · migration · entity/repo/operations/memory · deps ← DJA01-0

Try: Persist failed applicant row in tests. See: nullable `ineligible_reason` only — **no** `eligible` DB column; **no** `notified_via` column without product approval. Contract: supports failed business outcome text when policy writes it (**DJA02-2**).

**Acceptance:** No write path from register or eligibility GET until **DJA02-2** / **DJA02-3** unblocked.

**Tests:** Entity/repo round-trip.

**Out of scope:** `notified_via` persistence; reassessment fields.

---

- [ ] ### DJA02-1 — applicants + auth: ApplicantSessionPermission for eligibility routes

**R-A02-15** (auth) · ~ permission class under `apps/backend/common/manager_permission/` or auth-adjacent · deps ← DJA01-2

Try: Call permission with applicant vs user vs missing token. See: applicant OK; user token **403**; missing **401**. Contract: mock QA-22/23 behaviour analogue.

**Tests:** Unit tests on permission + token doubles.

**Out of scope:** Eligibility response body (**DJA02-3**).

---

- [ ] ### DJA02-2 — BLOCKED_PENDING_DECISION — eligibility evaluation / policy

**R-A02-15** (evaluation half) · ADR §4.7 programme policy

**Status:** **BLOCKED_PENDING_DECISION** — do not implement rules, attempt limits, cooldowns, or reassessment permissions.

**Dependencies:** Product approval; **DJA02-0** for fail persistence when approved.

**When unblocked:** Define what constitutes pass/fail decision, persistence, and interaction with `ineligible_reason`.

---

- [ ] ### DJA02-3 — BLOCKED_PENDING_DECISION — GET /api/v1/applicants/eligibility/ read contract

**R-A02-03,R-A02-06–R-A02-10,R-A02-12,R-A02-15** · ~ `get_eligibility.py` · `views/eligibility.py` · `serializers/eligibility.py` · `applicants/urls.py` · deps ← DJA02-0, DJA02-1, **OD-1**, **DJA02-2** as required

**Status:** **BLOCKED_PENDING_DECISION** — **OD-1:** behaviour when applicant is **REGISTERED** with **no eligibility decision yet**.

**Must not ship until approved:** Returning `eligible: true` solely because `application_status === REGISTERED`. Distinguish **(A)** no decision yet · **(B)** passed: `eligible: true`, `application_status: REGISTERED` · **(C)** failed: `eligible: false`, `NOT_ELIGIBLE`, reason from `ineligible_reason`. **No new status or response field** without spec revision.

**When unblocked:** Technical errors → non-200; not business ineligible. No User creation on pass.

**Tests (when unblocked):** QA-20–23 analogues + explicit (A)(B)(C) per **OD-1**.

---

- [ ] ### DJA02-4 — verification gate: Django eligibility tests documented

**R-A02-15** · ~ `docs/context-registry/testing.md` · deps ← DJA02-3 unblocked

**Out of scope:** Until **DJA02-3** ships.

---

- [ ] ### DJINT-0 — shared: client session explicit `applicant_id` (Django path)

Supports Django register/eligibility · ~ `shared/api/response-models/register-applicant.response.ts` (**`user_id` optional**) · `shared/services/handlers/applicantHandler.ts` · `shared/services/request/tokenStore.ts` · `authInterceptor.ts` · deps ← DJA01-4

Try: Register against Django with **DJINT-1** proxy. See: session stores **`applicant_id`** from response/JWT claim; does not require `user_id` on body. Contract: **mock handlers unchanged**; mock E2E still pass on mock dev.

**Tests:** tokenStore/handler unit; mock `A01-register` E2E regression on `npm run student:dev`.

**Out of scope:** Changing mock response shape.

---

- [ ] ### DJINT-1 — dev: Angular proxy/env to Django :8000

~ `shared/config/environments/environments.ts` · `apps/student-portal/proxy.conf.json` variant · `apps/backend` CORS · `docs/context-registry/backend.md` · deps ← DJA01-4

Try: `manage.py runserver` + documented npm script. See: register POST reaches Django. Contract: dual-track documented; mock remains default in `workflow.md` `dev_server`.

**Out of scope:** Eligibility until **DJA02-3**; CI matrix.

---

- [ ] ### DJINT-2 — human verify: Django dual-track checklist

~ subsection in this file **Human verify** · deps ← DJINT-0, DJINT-1; eligibility items after **DJA02-3**

Try: Manual register on Django. See: checklist recorded; mock task files untouched.

**Out of scope:** `/run-e2e` on Django; A-03.

## Human verify

- **Mock track (complete):** [A01-tasks.md](../student/A01-tasks.md) · [A02-tasks.md](../student/A02-tasks.md) — Node mock only.
- **DJA01-*** — Register against Django after **DJINT-1**; response has `applicant_id`, no `user_id`; applicant JWT carries `applicant_id`.
- **DJA02-*** — Eligibility GET on Django **blocked** until **OD-1** + **DJA02-2** / **DJA02-3** approved.
- **DJINT-0** — Mock E2E 12/12 still pass without mock edits.

## Scenarios

### DJA01 (register API — target Django)

| # | Area | Scenario | Expected | Because | Auto | Run as | Task |
|---|---|---|---|---|---|---|---|
| DJ-QA-08 | POST register | Given empty store. Do POST valid `/api/v1/register/applicant/`. | Then 201; `application_status` REGISTERED; `applicant_id` present; **no `user_id`**; tokens present. | Spec API contracts | scenario | api | DJA01-4 |
| DJ-QA-09 | POST register | Given CNIC on file. Do POST same CNIC. | Then 409 `DUPLICATE_CNIC`. | R-A01-06 | scenario | api | DJA01-4 |
| DJ-QA-10 | POST register | Given invalid CNIC. Do POST. | Then 422 `VALIDATION_FAILED` + `field_errors`. | R-A01-06 | scenario | api | DJA01-4 |
| DJ-QA-12 | POST register | Given email on file. Do POST new CNIC same email. | Then 409 `DUPLICATE_EMAIL`. | R-A01-06 | scenario | api | DJA01-4 |
| DJ-QA-13 | POST register | Given mobile on file. Do POST same mobile. | Then 409 `DUPLICATE_MOBILE`. | R-A01-06 | scenario | api | DJA01-4 |

### DJA02 (eligibility API — blocked)

| # | Area | Scenario | Expected | Because | Auto | Run as | Task |
|---|---|---|---|---|---|---|---|
| DJ-QA-20–23 | GET eligibility | Mock analogues QA-20–23 | Per **OD-1** + policy when **DJA02-3** unblocked | R-A02-15 | scenario | api | DJA02-3 |
| DJ-QA-A | GET eligibility | REGISTERED, no eligibility decision | **TBD — OD-1** | Product contract | — | — | BLOCKED |

## Open decisions

| ID | Topic | Blocks |
|----|--------|--------|
| **OD-1** | GET eligibility when **REGISTERED** and no eligibility decision yet (HTTP status + `EligibilityResult` shape without new fields) | **DJA02-3** |
| **OD-2** | Eligibility policy / evaluation / pass persistence rules | **DJA02-2** |
| **OD-3** | Applicant refresh: separate flow implemented vs deferral + interim session TTL (if infra cannot support safely) | **DJA01-2** closeout |
| **OD-4** | `notified_via` persistence (wire may stay null) | — (no column without approval) |
| **OD-5** | `RegisterApplicantResponse.user_id` optional in TypeScript (**DJINT-0**); mock may keep sending for compat | **DJINT-0** |
| **OD-6** | Legacy Django `POST /api/v1/applicants/` alias | Optional |
| **OD-7** | Staff `ApplicantView.post` vs public register | Post–DJA01-4 |
| **OD-8** | ADR §9 editorial vs Applicants consolidation | Docs |

## Requirements traceability (Django track)

| ID | Task(s) | Notes |
|----|---------|--------|
| R-A01-03–R-A01-08 | DJA01-4, DJA01-3 | Django consumer; mock unchanged |
| R-A01-09,R-A01-10 | — | UI only; mock E2E |
| R-A02-01–R-A02-17 | Mock **A02-0/1** complete | Django **DJA02-*** blocked except infra **DJA02-0/1** |
| R-A02-15 | DJA02-3 (blocked), DJA02-1 (auth) | |
| R-A02-07,R-A02-08 | DJA02-0, DJA02-3 | Fail reason field; GET when unblocked |

## Out of scope (entire DJ track)

- A-03 Create Password / User creation / password credentials
- Mock handler or mock task edits
- Eligibility spec revision (**OD-1** is product/API decision, not spec edit in this pass)
- `eligible` DB boolean; `notified_via` DB column without approval
- Invented eligibility policy