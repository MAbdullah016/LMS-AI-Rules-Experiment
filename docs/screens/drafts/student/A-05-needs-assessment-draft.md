# A-05 — Apply Needs Assessment (evidence draft)

> **Phase 0c** — evidence for `/run-requirements`; **not** a canonical screen spec.  
> **Contract:** [applicant-journey-contract.md](../../../product/applicant-journey-contract.md)

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-05 |
| **Name** | Apply — Needs Assessment |
| **Role** | student |
| **Type** | screen |
| **Route** | `/apply/needs-assessment` |
| **Build order** | 5 |
| **Stepper (target)** | Step 5 of 7 |

## Journey dependencies

| Direction | Step | Notes |
|-----------|------|--------|
| **Upstream (observed)** | **A-02** Eligibility pass | Direct navigation from eligibility UI |
| **Upstream (proposed)** | **A-04** login + progress | ADR resume at needs assessment when prior steps complete |
| **Downstream** | **A-06** Placement | Success → `/apply/placement` |

---

## Current UI, routes, guards, services

| Area | Evidence |
|------|----------|
| **Route** | `app.routes.ts` — `needs-assessment`, `applicantSessionGuard` |
| **Component** | `needs-assessment/needs-assessment.component.ts`, `.html`, `.css` |
| **Services** | `getQuestions()`, `submitAssessment()`; answers in `ApplyFlowService.answers`; `step.set(3)` legacy index |
| **UX** | One question at a time; radio options; Back/Next; Finish on last triggers POST |

### Observed UI behaviour

- Load: `GET` questions; error banner + implied retry via reload path.
- Answers accumulated client-side until final submit.
- Success: `applicationStatus` ← response; navigate placement.
- Validation error: jump to first missing question index.
- Back on first question → `/apply/eligibility`.

---

## Mock API (runtime)

| Endpoint | Handler | Auth | Behaviour |
|----------|---------|------|-----------|
| `GET /api/v1/assessment/questions/` | `assessment.handlers.ts` | Bearer (default) | Returns `questions` from `assessment-questions.json` or `TNA_QUESTIONS` seed |
| `POST /api/v1/applicants/assessment/` | `assessment.handlers.ts` | **Applicant** token (`lookupApplicant`) | Validates all answers; sets `placement` seed, `application_status: PLACED`; 403 if `eligible === false` |

### Request/response (observed)

- **Request:** `SubmitAssessmentRequest` — `answers` array.
- **Response:** `SubmitAssessmentResponse` — `applicant_id`, `application_status: 'PLACED'`.

**Gap:** Post-login **User** token fails `lookupApplicant` (403) — mock not aligned with ADR post-login context (U-2).

---

## Django (alignment track)

| Item | Status |
|------|--------|
| Assessment questions API | **Missing** on Django Applicants |
| Submit assessment | **Missing** |
| Placement engine | **Missing** (mock uses `PLACEMENT_SEED` placeholder) |

---

## ADR-aligned target behaviour (proposed)

| Topic | Target |
|-------|--------|
| **Session** | Post-login **User** bearer; role **`APPLICANT`** (U-2) |
| **Entry** | Via `next_step` / progress after **A-04** — not eligibility button |
| **Server** | Applicants persists answers; determines progress (U-6) |
| **Eligibility** | Must remain passed; failed applicants must not submit (consistent with U-5) |

---

## Evidence tags summary

| Tag | Examples |
|-----|----------|
| **Observed** | Applicant JWT; client-held answers; step index 3 |
| **Proposed** | User session; progress-gated entry |
| **Unresolved** | Whether questions GET requires User auth; idempotent resubmit |

---

## Open questions (unresolved)

- Resume mid-assessment after reload — server-stored partial answers vs restart (no persistence **Observed** in mock except final POST).
- Relationship between `ASSESSED` status literal in types vs mock sets `PLACED` on submit.
- Apply shell step index after 7-step realignment.

---

## Source files

| Path | Use |
|------|-----|
| `apps/student-portal/.../needs-assessment/*` | UI |
| `shared/services/handlers/assessmentHandler.ts` | Client |
| `shared/services/test/handlers/assessment.handlers.ts` | Mock |
| `shared/utils/constants/tna-questions.ts` | Default questions |