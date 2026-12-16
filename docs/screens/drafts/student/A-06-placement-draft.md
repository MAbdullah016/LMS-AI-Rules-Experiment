# A-06 — Apply Placement (evidence draft)

> **Phase 0c** — evidence for `/run-requirements`; **not** a canonical screen spec.  
> **Contract:** [applicant-journey-contract.md](../../../product/applicant-journey-contract.md)

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-06 |
| **Name** | Apply — Placement |
| **Role** | student |
| **Type** | screen |
| **Route** | `/apply/placement` |
| **Build order** | 6 |
| **Stepper (target)** | Step 6 of 7 |

## Journey dependencies

| Direction | Step | Notes |
|-----------|------|--------|
| **Upstream** | **A-05** Needs Assessment | Assessment POST creates placement in mock |
| **Downstream** | **A-07** Enrol | **Observed:** `confirmEnrolment()` on **this** page then navigate `/apply/enrol` |

---

## Current UI, routes, guards, services

| Area | Evidence |
|------|----------|
| **Route** | `placement`, `applicantSessionGuard` |
| **Component** | `placement/placement.component.ts`, `.html`, `.css` |
| **Services** | `getPlacement()`, `confirmEnrolment()`; updates `flow.placement`, `flow.enrolment`, `applicationStatus` |
| **Step** | `flow.step.set(4)` legacy |

### Observed UI behaviour

- Load placement details (track, cohort, schedule formatting helpers).
- Primary action **Confirm enrolment** (wording from template — archaeology: placement confirms enrol server-side).
- On confirm success → navigate **Enrol** screen with in-memory enrolment state.
- Errors on load or confirm surfaced as banners/messages.

### Inferred

- **Enrol** screen is celebratory/confirmation UI; business POST runs on Placement (**Observed** in `placement.component.ts`).

---

## Mock API (runtime)

| Endpoint | Handler | Auth | Behaviour |
|----------|---------|------|-----------|
| `GET /api/v1/applicants/placement/` | `placement.handlers.ts` | Applicant | 409 `ASSESSMENT_REQUIRED` if no `placement` on record |
| `POST /api/v1/applicants/enrol/` | `enrolment.handlers.ts` | Applicant | Called from **Placement** UI via `confirmEnrolment()`; idempotent if enrolment exists |

### POST enrol (observed)

- Requires `record.placement`.
- Creates `enrolment` with `ENROLLED` or `WAITLISTED`; updates `application_status` on applicant.
- **Does not** update `users.json` role.

---

## Django (alignment track)

| Item | Status |
|------|--------|
| Placement GET | **Missing** |
| Enrol POST | **Missing** |
| Applicants CRUD | Present — not apply-stage orchestration |

**Proposed (contract):** Clarify in **A-07** whether enrol confirmation API stays triggered from Placement vs Enrol screen — target UX **Unresolved**; ADR enrolment confirmation owned by Applicants regardless of which page initiates HTTP call.

---

## ADR-aligned target behaviour (proposed)

| Topic | Target |
|-------|--------|
| **Session** | Post-login User **`APPLICANT`** (U-2) |
| **Placement** | Server-persisted; progress reflects completed steps (U-6) |
| **Enrol trigger** | Leads to **A-07** confirmation + role promotion orchestration (U-1) — may remain one POST before Enrol view or move — **Unresolved** |

---

## Evidence tags summary

| Tag | Examples |
|-----|----------|
| **Observed** | Enrol POST from Placement; applicant auth |
| **Proposed** | User auth; progress-aware guards |
| **Unresolved** | Screen boundary Placement vs Enrol for POST |

---

## Open questions (unresolved)

- Target product: single “Confirm enrolment” on Placement vs separate action on Enrol screen.
- Waitlisted path UI and whether user reaches **LEARNER** role (ADR U-1 mentions successful **Enrolment Confirmation** — waitlist semantics **Unresolved**).
- Mock/Django placement algorithm (placeholder seed only today).

---

## Source files

| Path | Use |
|------|-----|
| `apps/student-portal/.../placement/*` | UI |
| `shared/services/handlers/placementHandler.ts` | Client GET |
| `shared/services/handlers/enrolmentHandler.ts` | Client POST |
| `shared/services/test/handlers/placement.handlers.ts` | Mock GET |
| `shared/services/test/handlers/enrolment.handlers.ts` | Mock POST |
| `shared/utils/constants/placement.ts` | `PLACEMENT_SEED` |