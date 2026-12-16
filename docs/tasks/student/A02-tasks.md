# A-02 — Tasks

**Design final:** A-02 matches the requirements
**Branch:** feat/A-02-apply-eligibility · **Spec:** docs/screens/student/A-02-eligibility.md

**Retired requirements:** number **14** merged into **R-A02-16** (see spec § Split). Active IDs **R-A02-01**–**R-A02-13**, **R-A02-15**–**R-A02-17** only.

## Code fit

~~~mermaid
flowchart LR
  types["shared-types · exists · shared/types/eligibility/eligibility.types.ts + shared/api/response-models/eligibility.response.ts"]
  api["api-client · exists · shared/services/handlers/eligibilityHandler.ts"]
  mock["mock-data · extend · shared/services/test/handlers/applicants.handlers.ts + new applicants-eligibility.test.ts"]
  app["student-portal · extend · eligibility.component.* + apply.guards.ts + app.routes.ts"]
  types --> api --> mock
  api --> app
~~~

Django Applicants eligibility HTTP is **out of scope** for these tasks (spec § Open Questions — parity unresolved).

## Tasks

- [x] ### A02-0 — api-client + mock-data: mock-first GET eligibility contract (eligible vs `application_status`, ineligible, auth errors)
R-A02-15 · ~ `shared/services/test/handlers/applicants.handlers.ts` (mock-data) ~ `shared/services/handlers/eligibilityHandler.ts` (api-client) · tests `shared/services/test/applicants-eligibility.test.ts` (mock-data), `shared/services/test/a02-eligibility-feature-check.test.ts` (mock-data)
Try: With applicant JWT after registration, call `GET /api/v1/applicants/eligibility/`; repeat with `eligible: false` on store record and with staff/missing token. See: 200 bodies keep **`eligible`** and **`application_status`** as separate fields (pass may return `eligible: true` + `REGISTERED`); ineligible returns `NOT_ELIGIBLE` + reason/notified_via; 403/404 on wrong token kind or missing applicant. Contract: `EligibilityResponse` / `EligibilityResult` (spec § API contracts); path `GET /api/v1/applicants/eligibility/`. Do **not** add reassessment wire fields or Django views.

- [x] ### A02-1 — student-portal: extend Apply Eligibility surface (five layout states, pass → Create Password, reassessment gate stub)
R-A02-01,R-A02-02,R-A02-03,R-A02-04,R-A02-05,R-A02-06,R-A02-07,R-A02-08,R-A02-09,R-A02-10,R-A02-11,R-A02-12,R-A02-13,R-A02-16,R-A02-17 · ~ `apps/student-portal/src/app/features/apply/eligibility/eligibility.component.ts` (student-portal) ~ `apps/student-portal/src/app/features/apply/eligibility/eligibility.component.html` (student-portal) ~ `apps/student-portal/src/app/features/apply/apply.guards.ts` (student-portal) · tests `apps/student-portal/src/app/features/apply/eligibility/eligibility.component.spec.ts` (student-portal), `apps/e2e/specs/student/A02-eligibility.spec.ts` (e2e) · deps ← A02-0
Try: Register then open Eligibility; probe load error + **Try again**; use store `eligible: false` for fail path; on pass click **Continue to create password**. Open `/apply/eligibility` without session → Register. See: **Loading**, **ShowingEligible**, **ShowingNotEligible**, **LoadFailed**, **ReassessmentOffered** absent when mock sends no permission (R-A02-13); badge from `application_status` only; no needs-assessment or password API on this route (R-A02-16). Contract: `getEligibility()` → `Envelope<EligibilityResponse>`; navigation `/apply/create-password`. Reassessment: expose a single gated affordance via a small helper that reads **future** server permission only — **no invented HTTP**; mock remains inert until wire exists.

## E2E deferrals

- After registration, Eligibility shows **Checking your application…** then eligible banner and Eligibility step 2 (**Loading** → **ShowingEligible**)
- Eligible outcome: sidebar badge reflects server `application_status` (may stay **Registered** while `eligible` is true); primary continue lands on `/apply/create-password` (not needs assessment)
- Ineligible applicant in mock store: outline **Not eligible**, reason, notification line when `notified_via` present; no continue to Create Password or needs assessment
- Load failure: error banner and **Try again** returns to loading then outcome (**LoadFailed**)
- No applicant session: direct `/apply/eligibility` redirects to Register (R-A02-01)
- No reassessment control when mock response has no server permission metadata (**ReassessmentOffered** not shown)

## Human verify

- A02-0 — Eligibility GET exercised against Node mock only; Django has no student eligibility route (`spec § Open Questions`).
- A02-1 — `eligible` vs `application_status` display on pass left **unresolved** (badge may show **Registered** while eligible); confirm product before changing mock to persist `ELIGIBLE`.

## Scenarios

### A02-0

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|---|---|---|---|---|---|
| QA-20 | GET eligibility | Given registered applicant token. Do GET `/api/v1/applicants/eligibility/`. | Then 200; `eligible` true; `application_status` from record (often REGISTERED); `reason` and `notified_via` null. | R-A02-15; separate wire fields | scenario | api |
| QA-21 | GET eligibility | Given applicant with `eligible: false` in store. Do GET. | Then 200; `eligible` false; `application_status` NOT_ELIGIBLE; reason string; `notified_via` EMAIL or SMS. | R-A02-15; fail body spec § Mock data | scenario | api |
| QA-22 | GET eligibility | Given staff token. Do GET. | Then 403 FORBIDDEN. | Spec error table | scenario | api |
| QA-23 | GET eligibility | Given no Authorization. Do GET. | Then 401. | testRouter auth | scenario | api |

### A02-1

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|---|---|---|---|---|---|
| QA-24 | Apply — Eligibility | Given post-registration session. Do land on `/apply/eligibility`. | Then **Checking your application…** then solid eligible banner; stepper Eligibility; badge from GET `application_status`. | R-A02-02,R-A02-03,R-A02-04,R-A02-06,R-A02-09 | scenario | browser |
| QA-25 | Apply — Eligibility | Given eligible outcome. Do click continue. | Then URL `/apply/create-password`. | R-A02-05,R-A02-17 | scenario | browser |
| QA-26 | Apply — Eligibility | Given ineligible mock record. Do load Eligibility. | Then outline **Not eligible**, reason; optional notification line; no password/assessment CTA. | R-A02-07,R-A02-08,R-A02-12,R-A02-13 | scenario | browser |
| QA-27 | Apply — Eligibility | Given API unreachable on first GET. Do **Try again** after recovery. | Then error banner, then successful outcome after retry. | R-A02-10 | scenario | browser |
| QA-28 | Apply — Eligibility | Given no applicant session. Do open `/apply/eligibility`. | Then redirect Register; no result shown. | R-A02-01 | scenario | browser |
| QA-29 | Apply — Eligibility | Given ineligible without reassessment metadata. Do view page. | Then no reassessment-labelled control (only fail UI). | R-A02-11,R-A02-13 | unit | browser |

**Needs no QA:** Django eligibility endpoint (not shipped); programme attempt limits/cooldown (unresolved); reassessment HTTP (unresolved).

**Cannot be tested as-is:** Reassessment activation flow end-to-end until Applicants wire exists (R-A02-11 action half) — unit gate only until contract lands.

## Feature check

- A02-0: saved `shared/services/test/a02-eligibility-feature-check.test.ts` (QA-20–23; API task — no browser)
- A02-1: saved `apps/e2e/specs/student/A02-eligibility.spec.ts` + `npm run test:eligibility-reassessment` (QA-24–28 E2E; QA-29 unit; 2026-12-16 run)

## Completed

### A02-0 — done

**Shipped:** Mock-first `GET /api/v1/applicants/eligibility/` contract locked by router tests; existing handler and `getEligibility()` unchanged. npm scripts `test:applicants-eligibility` and `test:a02-eligibility-feature-check-api`. Feature-check exam saved (QA-20–23).
**Review focus:** Implementation work lives in `13981fd`; this commit records checkbox, feature-check, and verification only.
**Human look:**
- New types: none
- New saved keys or fields: none (GET does not persist `ELIGIBLE`)
- New public functions: none (tests only)
**Patterns:** Dual suite — builder `applicants-eligibility.test.ts` + feature-check `a02-eligibility-feature-check.test.ts` (mirrors A-01).
**Touch:** mock-data (`shared/services/test`), api-client (`eligibilityHandler.ts` verified, not modified in shipped work)

Red run: not recorded (handler pre-existed; task added tests only).

### A02-1 — done

**Shipped:** Eligibility screen — five states, `getEligibility()` integration, pass continue → `/apply/create-password`, fail/load/reassessment-gate stub; `createPasswordGuard` on route (session only — see A-03 dependencies); E2E + unit tests.
**Review focus:** Create Password route/handler eligibility enforcement deferred to A-03; do not treat journey as ADR-complete.
**Human look:**
- New types: none
- New saved keys or fields: none on eligibility GET
- New public functions: `reassessmentAffordance()` (returns null until wire exists)
**Patterns:** Reassessment gate in `eligibility-reassessment.ts`; colocated tsx unit spec; Playwright spec mirrors A-01 register helpers.
**Touch:** student-portal (eligibility, guards, routes), e2e, `package.json` script, `docs/context-registry/testing.md`

## Verification (A02-0)

**Status:** PASS · **Blocking:** none · **Pending:** Django parity (`## Human verify` A02-0).

**Notes:** Graded mock router + handler against spec § API contracts and A02-0 Try/See. Supplementary builder suite `applicants-eligibility.test.ts` (6/6) covers 404, no `ELIGIBLE` disk persist — not duplicated in feature-check exam per A01 pattern.

### Suite

| Gate | Result | Command |
|------|--------|---------|
| Feature-check exam | pass | `npm run test:a02-eligibility-feature-check-api` (4/4) |
| Builder API suite | pass | `npm run test:applicants-eligibility` (6/6) |
| E2E | n/a | API-only task |
| Regression | none | — |

**Test subset (A02-0):**

| File | Command |
|------|---------|
| `shared/services/test/a02-eligibility-feature-check.test.ts` | `npm run test:a02-eligibility-feature-check-api` |
| `shared/services/test/applicants-eligibility.test.ts` | `npm run test:applicants-eligibility` |

## Requirements traceability

| ID | Task | Check |
|----|------|-------|
| R-A02-01 | A02-1 | QA-28 / E2E |
| R-A02-02 | A02-1 | QA-24 |
| R-A02-03 | A02-1 | QA-24 |
| R-A02-04 | A02-1 | QA-24 |
| R-A02-05 | A02-1 | QA-25 |
| R-A02-06 | A02-1 | QA-24 |
| R-A02-07 | A02-1 | QA-26 |
| R-A02-08 | A02-1 | QA-26, QA-24 badge |
| R-A02-09 | A02-1 | QA-24 |
| R-A02-10 | A02-1 | QA-27 |
| R-A02-11 | A02-1 | QA-29; activation deferred |
| R-A02-12 | A02-1 | QA-26 |
| R-A02-13 | A02-1 | QA-29 |
| R-A02-15 | A02-0 | QA-20–23 · saved exam + builder suite (6/6) |
| R-A02-16 | A02-1 | Static: `eligibility.component.*` calls only `getEligibility()`; no `createPassword`/login APIs; E2E fail path has no continue |
| R-A02-17 | A02-1 | QA-25 |

## Verification (A02-1)

**Status:** PASS (A02-1 scope only) · **Blocking:** none for Eligibility screen task · **Feature-check:** saved (5/5 E2E, 2/2 unit, build pass) · **Not claimed:** ADR-complete Create Password journey or server-side eligibility enforcement on `/apply/create-password`.

**Graded:** Task Try/See/Contract; R-A02-01–R-A02-13, R-A02-16, R-A02-17 (not R-A02-15 — A02-0).

### Suite (this run)

| Gate | Result | Command |
|------|--------|---------|
| Reassessment unit | pass | `npm run test:eligibility-reassessment` (2/2) |
| Typecheck | pass | `npx ng build student-portal --configuration=development` |
| Feature-check E2E | pass | `npm run e2e -- --project=student-portal apps/e2e/specs/student/A02-eligibility.spec.ts` (5/5) |

**Prerequisite:** `npm run student:dev` (mock `:3000`, portal `:4200`).

### Five UI states (spec layout)

| State | Evidence |
|-------|----------|
| Loading | `role=status` copy in template; E2E reaches eligible after register (transient) |
| ShowingEligible | E2E eligible banner + **Continue to create password** + **Registered** badge |
| ShowingNotEligible | E2E mocked GET ineligible — reason, notification, no continue |
| LoadFailed | E2E abort + **Try again** → eligible |
| ReassessmentOffered (absent) | Unit + E2E ineligible — no reassessment control (mock has no permission wire) |

`eligible` branches UI; `application_status` drives badge via `ApplyFlowService` on GET success (pass may show **Registered** while `eligible: true` — unresolved OQ).

### R-A02-16 verification

`apps/student-portal/src/app/features/apply/eligibility/eligibility.component.ts` imports **`getEligibility` only** from `@lms/services`; navigation is `Router.navigateByUrl` to create-password when `result.eligible` — **no** `createPassword()`, **no** sign-in/login calls on this route.

## A-03 dependencies (outside A02-1 grade)

Recorded per guard investigation — **not** fixed in A02-1 feature-check:

| Gap | Detail | Owner |
|-----|--------|--------|
| **Create Password route gate** | `createPasswordGuard` (`apply.guards.ts`) checks **Applicant session only** — does **not** verify eligibility pass. Direct URL `/apply/create-password` is reachable with session before/without pass. | **A-03** (guard and/or server progress) |
| **Mock password POST** | `shared/services/test/handlers/account.handlers.ts` — `POST /api/v1/applicants/password/` requires `enrolment.status === 'ENROLLED` (`NOT_ENROLLED`), **not** `eligible` / eligibility pass. Misaligned with ADR U-2/U-3 target; does not secure happy-path password submit after eligibility-only register. | **A-03** (handler + client contract) |
| **Create Password UI** | Legacy step 6 / enrolment-oriented copy; submit still calls existing `createPassword()` | **A-03** |
| **`accountGuard`** | Retained in `apply.guards.ts`; unused on routes — legacy enrol-first reference | **A-03** reconciliation |

**Explicit:** A02-1 proves Eligibility behaviour and **continue-after-pass navigation** only. Full pre-login Create Password security is **not** ADR-complete until A-03.

## Registry updates

### `docs/context-registry/data-layer.md` — **Note (no delta)**

Eligibility GET reads existing `applicants.json` rows; mock handler does not persist pass to `ELIGIBLE` today (spec § Legacy behaviour row 10). No new entity map or fixture keys required for A-02 tasks.