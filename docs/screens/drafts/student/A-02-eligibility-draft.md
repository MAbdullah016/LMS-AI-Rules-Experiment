# A-02 — Apply Eligibility (evidence draft)

> **Phase 0c** — evidence for `/run-requirements`; **not** a canonical screen spec.  
> **Contract:** [applicant-journey-contract.md](../../../product/applicant-journey-contract.md) · **Archaeology:** [A-0J-apply-journey-archaeology.md](../../../product/A-0J-apply-journey-archaeology.md) · **ADR:** [adr-applicant-lifecycle-user-after-eligibility.md](../../../architecture/adr-applicant-lifecycle-user-after-eligibility.md)

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-02 |
| **Name** | Apply — Eligibility |
| **Role** | student |
| **Type** | screen |
| **Route** | `/apply/eligibility` |
| **Build order** | 2 |
| **Stepper (target)** | Step 2 of 7 — Registration → Eligibility → … ([contract](../../../product/applicant-journey-contract.md) §1) |

## Journey dependencies

| Direction | Step | Notes |
|-----------|------|--------|
| **Upstream** | **A-01** Register | Success navigates here (`register.component.ts` ~107); requires applicant session from registration POST |
| **Downstream (observed)** | Needs assessment | `eligibility.component.ts` `next()` → `/apply/needs-assessment` |
| **Downstream (proposed)** | **A-03** Create Password | ADR + contract after eligibility **pass**; no User on pass alone (U-1, U-5) |

---

## Current UI, routes, guards, services

| Area | Evidence |
|------|----------|
| **Route** | `app.routes.ts` — child `eligibility`, `canActivate: [applicantSessionGuard]` |
| **Guard** | `apply.guards.ts` — `tokenStore.getUser()?.role === 'APPLICANT'` (does not inspect mock `auth.kind`) |
| **Component** | `apps/student-portal/.../eligibility/eligibility.component.ts`, `.html`, `.css` |
| **Services** | `getEligibility()` from `@lms/services` (`eligibilityHandler.ts`); `ApplyFlowService` — `step.set(2)`, `applicationStatus` updated on success |
| **Shell** | `apply-shell` — stepper index from `flow.step`; badge from `applicationStatus` |

### Observed UI behaviour

- On init: loading → `GET` eligibility → banner for **Eligible** or **Not eligible**.
- **Pass:** copy says “Continue to the short needs assessment”; button **Start needs assessment** → `/apply/needs-assessment` (**Observed** — contradicts contract step 3).
- **Fail:** outline banner + `reason` + notification line (email/SMS); **no** retry/correction UI (**Observed**).
- Error path: generic message + **Try again** re-calls `load()`.

### Inferred

- Header remains **Applicant** (apply shell); status badge driven by `application_status` from response (may show **Registered** while `eligible: true` if mock did not persist `ELIGIBLE` — see Mock API).

---

## Mock API (runtime)

| Item | Detail |
|------|--------|
| **Endpoint** | `GET /api/v1/applicants/eligibility/` (`api_url.ts` `APPLICANTS.ELIGIBILITY`) |
| **Handler** | `shared/services/test/handlers/applicants.handlers.ts` (lines ~69–83) |
| **Auth** | Default `requireAuth: true` → Bearer token; `lookupApplicant` requires `auth.kind === 'applicant'` |
| **Response type** | `EligibilityResponse` / `EligibilityResult` (`eligibility.types.ts`) |

### Observed handler behaviour

- `eligible = record.eligible !== false` (default pass unless `eligible: false` in `applicants.json`).
- Returns `application_status`: if not eligible → `NOT_ELIGIBLE`; if eligible → **unchanged** stored status (often `REGISTERED`) — **does not write** `ELIGIBLE` to disk on pass.
- `reason`, `notified_via` when ineligible.

### Errors

- 403 / 404 via `lookupApplicant` if wrong token kind or missing applicant.

---

## Django (alignment track)

| Item | Status |
|------|--------|
| **HTTP eligibility API** | **Missing** — `apps/backend/applicants/urls.py` has CRUD/list/detail/by-user only |
| **Applicant model** | `application_status` field exists (`applicants/models/applicant.py`); eligibility evaluation **not** exposed to student portal |
| **Registration** | Legacy `registration/` creates User+Applicant at register — **not** consumed by A-01 mock flow |

**Proposed (ADR):** Applicants owns evaluation, result persistence, reassessment; fail creates **no** User (U-5).

---

## ADR-aligned target behaviour (proposed)

| Topic | Target |
|-------|--------|
| **Pass** | Persist eligibility outcome; enable **Create Password** only; **no** User creation (U-3, U-5) |
| **Fail** | Persist fail; **no** password; Applicants owns reassessment when policy allows (§4.7) |
| **Client** | **Must not** decide eligibility or bypass server result; navigate per server/`next_step` when progress exists (contract §4 — post-login); pre-login pass route → **A-03** |
| **Auth context** | Pre-login **applicant** session (U-2) |

---

## Evidence tags summary

| Tag | Examples |
|-----|----------|
| **Observed** | GET on load; pass → needs-assessment route; guard + handler auth kind |
| **Inferred** | WALKTHROUGH “Eligible” label vs `REGISTERED` status on pass |
| **Proposed** | Pass → create-password; server-side persist `ELIGIBLE`; policy-driven reassessment |
| **Unresolved** | Programme policy (below); whether GET should mutate status |

---

## Open questions (unresolved)

### Eligibility programme policy (mandatory open — do not invent)

- Maximum verification **attempts**
- **Cooldown** between attempts
- Which registration fields may be **corrected** before reassessment
- **Final rejection** / no further attempts
- HTTP shape for **reassessment** (repeat GET vs update applicant vs dedicated POST)

### Product / spec

- Notification copy (`notified_via`) — required in target or legacy mock-only?
- Persist `application_status: ELIGIBLE` on pass vs derive from `eligible` flag only?

---

## Source files

| Path | Use |
|------|-----|
| `apps/student-portal/src/app/features/apply/eligibility/*` | UI |
| `apps/student-portal/src/app/features/apply/apply.guards.ts` | Guard |
| `shared/services/handlers/eligibilityHandler.ts` | Client API |
| `shared/services/test/handlers/applicants.handlers.ts` | Mock GET |
| `shared/services/test/applicantStore.ts` | `lookupApplicant`, `eligible` flag |
| `shared/types/eligibility/eligibility.types.ts` | Wire types |
| `docs/WALKTHROUGH.md` §1 row 2 | Manual test notes |