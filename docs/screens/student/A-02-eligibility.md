# A-02 — Apply Eligibility

## Metadata

| Field | Value |
|-------|--------|
| **Ref** | A-02 |
| **Name** | Apply — Eligibility |
| **Role** | student |
| **App / package** | `student-portal` |
| **Type** | screen |
| **Route** | `/apply/eligibility` |
| **Status** | design |
| **Sources** | Phase 0c draft [A-02-eligibility-draft.md](../drafts/student/A-02-eligibility-draft.md); architecture [adr-applicant-lifecycle-user-after-eligibility.md](../../architecture/adr-applicant-lifecycle-user-after-eligibility.md); [applicant-journey-contract.md](../../product/applicant-journey-contract.md) |

## Context

Phase 0 spoken checklist (from evidence draft):

| Question | Answer |
|----------|--------|
| Design files | None |
| Live reference | `npm run student:dev` → `http://localhost:4200/apply/eligibility` (after **A-01** registration) |
| Environment URLs | Mock API `:3000`; student portal `:4200` |
| Related docs | [A-0J-apply-journey-archaeology.md](../../product/A-0J-apply-journey-archaeology.md), [A-01-register.md](A-01-register.md) (upstream), journey contract |
| Replaces / extends | Extends built Eligibility surface; **target** journey order per contract (pass → Create Password) |
| Other attachments | None |

**Runtime scope:** These requirements name **mock-first** consumer behaviour for `GET /api/v1/applicants/eligibility/` during apply dev. **Proposed target** rules (ADR-aligned pass/fail, no User on this step, Create Password next) apply to product behaviour regardless of track; **Django** eligibility HTTP is **not** implemented — alignment expectations are documented under Open Questions, not as shipped runtime.

## Legacy behaviour

| # | Area | Legacy does | Evidence |
|---|------|-------------|----------|
| 1 | Route guard | `/apply/eligibility` requires applicant session (`applicantSessionGuard`) | `app.routes.ts:25-28`; `apply.guards.ts:8-10` |
| 2 | Stepper | Sets apply shell step index **2** on load | `eligibility.component.ts:27` |
| 3 | Load | On init, calls `getEligibility()` once | `eligibility.component.ts:26-28,31-40` |
| 4 | Loading | Shows **Checking your application…** while request in flight | `eligibility.component.html:4-5` |
| 5 | Pass UI | **Eligible** solid banner; primary **Start needs assessment** → `/apply/needs-assessment` | `eligibility.component.html:12-18`; `eligibility.component.ts:43-45` |
| 6 | Fail UI | **Not eligible** outline banner; shows `reason`; notification line email/SMS | `eligibility.component.html:20-24` |
| 7 | Load error | Banner + **Try again** re-invokes load | `eligibility.component.html:6-10` |
| 8 | Status badge | Updates `ApplyFlowService.applicationStatus` from response | `eligibility.component.ts:38` |
| 9 | Mock GET | `GET /api/v1/applicants/eligibility/`; applicant token; `lookupApplicant` | `applicants.handlers.ts:69-83`; `eligibilityHandler.ts:7-10` |
| 10 | Mock pass logic | `eligible !== false`; does not persist `ELIGIBLE` to disk on pass | `applicants.handlers.ts:75-77` |
| 11 | Mock fail logic | `application_status` returned as `NOT_ELIGIBLE` when ineligible | `applicants.handlers.ts:77` |

Covered: 1→R-A02-01; 2→R-A02-02; 3,4→R-A02-03,R-A02-04; 5→R-A02-06; 6→R-A02-07,R-A02-08; 7→R-A02-10; 8→R-A02-09; 9→R-A02-03,R-A02-15; 10→(target R-A02-09 — mock gap); 11→R-A02-08,R-A02-12.

R-A02-05 (pass → Create Password), R-A02-11–R-A02-13, R-A02-16, and R-A02-17 have no single legacy row; legacy row 5 contradicts R-A02-05.

Out of scope: 5 (legacy navigation target only — superseded by target requirements).

## States

| # | State | Entered when | Leaves to | Who or what triggers it |
|---|-------|----------------|-----------|-------------------------|
| 1 | Loading | Eligibility route shown | ShowingEligible, ShowingNotEligible, or LoadFailed | Screen init starts eligibility read |
| 2 | ShowingEligible | Server reports eligible | None on screen (navigation to Create Password) | Successful eligibility response with eligible outcome |
| 3 | ShowingNotEligible | Server reports not eligible | ReassessmentOffered (when permitted) or None | Successful eligibility response with not eligible outcome |
| 4 | LoadFailed | Eligibility read fails (network or error envelope) | Loading | User activates **Try again** or screen re-loads eligibility |
| 5 | ReassessmentOffered | Server indicates reassessment is permitted while not eligible | Loading (user follows server affordance) | User activates server-provided reassessment control (R-A02-11) |

Reload or loss of applicant session while on Eligibility returns the user to Register via guard — not a named state on this screen.

## Summary

After **A-01**, the applicant lands on automatic eligibility verification inside the apply shell: one eligibility read on entry, then **Loading**, a pass or fail outcome driven solely by server **`eligible`**, load **error retry**, or—when permitted—an extra **reassessment** affordance on the not-eligible path. The sidebar **Application status** badge reflects server **`application_status`** (labels via shared status maps), independent of how pass/fail UI branches on **`eligible`**. Pass offers a primary continue control to **Create Password** at `/apply/create-password`; fail shows reason and optional notification channel copy without password, assessment, or login paths. This surface does not create a User, does not call password or login APIs, and does not define programme reassessment policy or Django eligibility HTTP.

**Order:** Build #2 in [docs/screens/INDEX.md](../INDEX.md); delivery [docs/tasks/student/A02-tasks.md](../../tasks/student/A02-tasks.md).

## Layout

Apply shell: portal header **Applicant**, sidebar **Application status** badge (from `ApplyFlowService` after a successful read), stepper on **Eligibility** (step 2). Main column title **Application status**; outcome region below. Responsive: full-width banners and actions stack on narrow viewports (design-owned).

### Loading — R-A02-02, R-A02-03, R-A02-04

```
┌ Header: Applicant · programme title ─────────────────────────────┐
│ Side: [Registered]  Stepper: … ─ ● Eligibility ─ …               │
├──────────────────────────────────────────────────────────────────┤
│ Application status                                               │
│ Checking your application…                    (role=status)      │
└──────────────────────────────────────────────────────────────────┘
```

Badge may still show **Registered** from **A-01** until the first successful eligibility response updates `application_status` (R-A02-08, R-A02-09).

### ShowingEligible — R-A02-02, R-A02-06, R-A02-09, R-A02-17

Branch on server **eligible outcome** (`EligibilityResult.eligible === true`). Solid banner: application passed automatic verification. Primary control (design copy e.g. **Continue to create password**) — not legacy **Start needs assessment**.

```
│ Application status                                               │
│ ┌ Eligible (solid banner) ─────────────────────────────────────┐ │
│ │ Passed automatic verification.                               │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ [ Continue to create password ]                                  │
```

Sidebar badge label from **`application_status`** only (may read **Registered** while `eligible` is true — R-A02-09; Open Questions).

### ShowingNotEligible — R-A02-02, R-A02-07, R-A02-08, R-A02-12, R-A02-13

Branch on server **not eligible outcome** (`EligibilityResult.eligible === false`). Outline banner **Not eligible**, server `reason`. Notification sentence only when `notified_via` is non-null (R-A02-07).

```
│ Application status                                               │
│ ┌ Not eligible (outline banner) ───────────────────────────────┐ │
│ │ {reason}                                                       │ │
│ │ We have sent you a notification by email.   (if notified_via)  │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ (no Create Password · no Needs Assessment)                       │
```

### LoadFailed — R-A02-10

```
│ Application status                                               │
│ ┌ Error (outline banner) ── {envelope message} ────────────────┐ │
│ [ Try again ]                                                    │
```

**Try again** re-enters **Loading** via a new eligibility read.

### ReassessmentOffered — R-A02-11

Same as **ShowingNotEligible**, plus exactly one additional control when the server supplies an explicit reassessment-permitted indication (label and handler per future Applicants wire — **not named in this spec**). No second eligibility-attempt control when that indication is absent (R-A02-13).

```
│ … Not eligible banner + reason …                                 │
│ [ {server-provided reassessment label} ]                         │
```

Activating that control starts the server-defined reassessment flow (may return to **Loading** after a subsequent eligibility read). Mock runtime today has **no** reassessment fields on `EligibilityResult` — affordance is inert in mock until product defines wire (Open Questions).

Focus: after **LoadFailed**, focus moves to **Try again**; after **ShowingEligible**, primary continue is the default actionable control (design-owned).

## Code shape

Legend: **◇** exists, this gate calls and does not change it; **+** exists, this gate changes behaviour or presentation on the surface.

```
┌ package @lms/types ──────────────────────────────────────────────┐
│ ┌ EligibilityResult ◇ ─────────────────────────────────────────┐ │
│ │ eligible · application_status · reason · notified_via        │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ApplicationStatus ◇ · NotificationChannel ◇                      │
└──────────────────────────────────────────────────────────────────┘
              │
              ▼
┌ package @lms/api ────────────────────────────────────────────────┐
│ EligibilityResponse ◇ (= EligibilityResult)                      │
│ Envelope / ErrorEnvelope ◇                                       │
└──────────────────────────────┬───────────────────────────────────┘
              │ getEligibility
              ▼
┌ package @lms/services (handlers) ─────────────────────────────────┐
│ ┌ eligibilityHandler ◇ ────────────────────────────────────────┐ │
│ │ getEligibility() → Envelope<EligibilityResponse>               │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ API_URL.APPLICANTS.ELIGIBILITY ◇                                 │
└──────────────────────────────┬───────────────────────────────────┘
              │ httpClient.get (requireAuth: true, applicant JWT)
              ▼
┌ package @lms/utils ──────────────────────────────────────────────┐
│ APPLICATION_STATUS_LABELS ◇ · APPLICATION_STATUS_OUTLINED ◇      │
│ APPLY_STEPS ◇                                                    │
└──────────────────────────────────────────────────────────────────┘

┌ package student-portal ────────────────────────────────────────────┐
│ ┌ apply shell ◇ ───────────────────────────────────────────────┐ │
│ │ step 2 · badge from ApplyFlowService.applicationStatus         │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌ Eligibility surface + ───────────────────────────────────────┐ │
│ │ on init: set step 2 · call getEligibility once                 │ │
│ │ outcome UI branches on result.eligible (not badge enum alone)  │ │
│ │ on success: flow.applicationStatus ← result.application_status │ │
│ │ pass: navigate `/apply/create-password` on primary continue    │ │
│ │ fail: render reassessment control only when server indicates   │ │
│ │      explicit permission (wire TBD — no client field names)    │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ apply routes: child `eligibility` · applicantSessionGuard ◇      │
│ ApplyFlowService ◇ — step, applicationStatus                     │
└──────────────────────────────────────────────────────────────────┘
```

**What this locks:** single consumer call `getEligibility`; pass/fail gates on `EligibilityResult.eligible`; badge on `application_status`; pass navigation to `/apply/create-password`; reassessment UI gated on future server permission metadata, not client policy.

**What stays free:** exact banner copy, primary button label, CSS, private `load()`/`next()` names, how reassessment action is bound once wire exists.

Verify: none yet.

Not called from this surface: `createPassword`, applicant password POST, sign-in, needs-assessment POST/GET, placement, enrolment, progress `next_step` GET, User creation.

## Requirements

### Entry and apply shell

The applicant reaches Eligibility after successful **A-01** registration (handoff to this route), inside the apply shell on journey step **Eligibility** (build order 2).

- **R-A02-01** — WHEN the user opens `/apply/eligibility` without a valid pre-login applicant session, the system SHALL NOT show the eligibility result and SHALL redirect per apply entry rules (to Register).

Example: open `/apply/eligibility` with no session → Register route.

- **R-A02-02** — WHILE Eligibility is shown, the system SHALL show the apply shell with step **Eligibility**, header label **Applicant**, and **Application status** from the server `application_status` on a successful eligibility read (R-A02-08, R-A02-09).

### Server eligibility read

Eligibility outcome is loaded from the server; the client does not decide pass or fail. Pass/fail uses the server **`eligible`** field (wire model); **Application status** badge uses **`application_status`** — not assumed interchangeable (see Open Questions).

- **R-A02-03** — WHEN Eligibility is shown, the system SHALL request the current eligibility outcome from the Applicants eligibility read API using the pre-login applicant session.

- **R-A02-04** — WHILE the eligibility read is in flight, the system SHALL show status text **Checking your application…** and SHALL NOT show a final eligible or not eligible outcome.

- **R-A02-10** — WHEN the eligibility read fails, the system SHALL show the error message and control **Try again**, and WHEN the user activates **Try again**, the system SHALL request the eligibility outcome again.

Example: mock API unreachable → error banner; **Try again** triggers another GET.

### Eligible outcome

A passing verification lets the applicant continue toward account setup only—not assessment or login on this screen.

- **R-A02-06** — WHEN the server reports an eligible outcome, the system SHALL show a solid banner stating the application passed automatic verification (eligible).

- **R-A02-09** — WHEN the server reports an eligible outcome, the system SHALL update **Application status** from the server response `application_status` (sidebar badge).

- **R-A02-17** — WHEN the server reports an eligible outcome, the system SHALL show a primary continue control toward Create Password.

- **R-A02-05** — WHEN the server reports an eligible outcome and the user activates the primary continue control, the system SHALL navigate to Create Password at `/apply/create-password`.

Example: eligible → user continues → URL `/apply/create-password` (not Needs Assessment).

### Not eligible outcome

A failed verification is shown from the server; no account or password path is offered.

- **R-A02-07** — WHEN the server reports a not eligible outcome, the system SHALL show an outline banner **Not eligible**, the server-provided reason, and WHEN the server supplies notification channel text, the notification line (email or SMS per server).

- **R-A02-08** — WHEN the server reports a not eligible outcome, the system SHALL update **Application status** to reflect not eligible per server `application_status`, and SHALL NOT show a control that navigates to Create Password or Needs Assessment based on client-side eligibility.

- **R-A02-12** — The system SHALL NOT treat the applicant as eligible for Create Password or later apply steps when the server reports a not eligible outcome.

### Reassessment (capability without programme policy)

Reassessment is allowed only when the server permits it; this spec does not define attempt limits or correction rules.

- **R-A02-11** — WHEN the server includes an explicit reassessment-permitted indication after a not eligible outcome, the system SHALL show only the server-indicated reassessment affordance (label and action per server contract), and WHEN the user activates that affordance, the system SHALL start the server-defined reassessment flow (which may include a new eligibility read). WHEN that indication is absent, reassessment affordances SHALL NOT be shown (R-A02-13).

- **R-A02-13** — WHEN the server indicates reassessment is not permitted, the system SHALL NOT show controls labelled or behaving as a new eligibility attempt except **Try again** for load failures (R-A02-10).

### Runtime and architectural boundaries (mock consumer + ADR)

- **R-A02-15** — For mock-first development, the eligibility read SHALL use `GET /api/v1/applicants/eligibility/` with the applicant session established at registration (**Observed** handler today; **proposed target** persists pass/fail per Applicants module when mock is migrated).

- **R-A02-16** — WHILE Eligibility is shown or during eligibility evaluation on this screen, the system SHALL NOT create a User record and SHALL NOT invoke password-setup or login flows (**Proposed** per ADR U-5; **observed** mock creates no User on this step). WHEN the server reports an eligible outcome, the system SHALL NOT permit password creation on this screen except by navigating to Create Password per R-A02-05 (eligibility pass alone does not create a User).

## Open Questions

### Deferred or answered for this spec scope

- Whether **A-02** requirements apply to Django HTTP at runtime before an Applicants eligibility API exists.
  Recommended: Keep EARS mock-scoped for consumer path; Django alignment as non-runtime table below.
  **Answered (A-02 spec scope only):** Runtime consumer is mock `GET /api/v1/applicants/eligibility/` until a separate revision names Django as consumer.

- How **`eligible`** (pass/fail outcome) relates to **`application_status`** (sidebar badge vocabulary).
  Recommended: Treat as separate wire fields per `EligibilityResult` (`eligible` boolean + `application_status` enum); do not assume they are interchangeable.
  **Answered (A-02 spec scope only):** Pass/fail UI and navigation gates use server **`eligible`** / not eligible outcome (R-A02-06–R-A02-08, R-A02-12). **Application status** badge uses server **`application_status`** (R-A02-08, R-A02-09). Whether pass must set `application_status` to `ELIGIBLE` vs leave `REGISTERED` while `eligible: true` is **Unresolved** (table).

- Whether **R-A02-01** redirect without applicant session is regression-gated.
  Recommended: Document observed guard; add saved E2E when A-02 tasks exist.
  **Answered (A-02 spec scope only):** R-A02-01 matches **observed** `applicantSessionGuard` behaviour; **not** independently verified by saved Playwright (no A-02 spec file yet).

- Whether fail notification copy (`notified_via`) is mandatory product behaviour or mock-only flourish.
  Recommended: Show notification line only when server returns `notified_via`; do not require real email/SMS in practice monorepo.
  **Answered (A-02 spec scope only):** R-A02-07 displays server-supplied channel text when present; delivery mechanism out of scope.

- Primary continue label on pass (**Start needs assessment** legacy vs Create Password wording).
  Recommended: Requirement is navigation target (R-A02-05); exact button label is design-phase copy.
  **Answered (A-02 spec scope only):** EARS binds route `/apply/create-password`, not legacy button text.

### Unresolved product decisions (outside this specification)

| Topic | Status |
|-------|--------|
| **`eligible` vs `application_status` on pass** | Unresolved — e.g. mock may return `eligible: true` with `application_status: REGISTERED`; whether badge must show **Eligible** via enum `ELIGIBLE` or derived display rules |
| Eligibility **attempt limits** | Unresolved — ADR §10.4 programme policy |
| **Cooldown** between eligibility attempts | Unresolved |
| **Permitted correction fields** before reassessment | Unresolved |
| **Final rejection** (no further attempts) | Unresolved |
| **Reassessment HTTP contract** (repeat GET vs update applicant vs dedicated POST) | Unresolved |
| Django Applicants eligibility API shape and parity with mock | Unresolved — no Django apply eligibility HTTP today (`apps/backend/applicants/urls.py`) |

## Navigation

| Direction | Target | Trigger | Requirements |
|-----------|--------|---------|--------------|
| In | `/apply/eligibility` | Successful **A-01** registration navigates here | (A-01 R-A01-08); session required R-A02-01 |
| In | `/apply/eligibility` | Direct URL with valid applicant session | R-A02-01, R-A02-02 |
| Out | `/apply/register` | Open route without applicant session (guard) | R-A02-01 |
| Out | `/apply/create-password` | User activates primary continue on **eligible** outcome | R-A02-05 |
| Stay | `/apply/eligibility` | **Try again** after load failure | R-A02-10 |
| Stay / flow TBD | (server-defined) | User activates server-permitted reassessment affordance | R-A02-11 |

No navigation to `/apply/needs-assessment`, sign-in, or password creation on this route except pass continue to Create Password.

## Mock data

Handler module: `shared/services/test/handlers/applicants.handlers.ts` (via `shared/services/test/testRouter.ts`).

Persistence: `backend/applicants.json` through `applicantStore`; optional `eligible: false` and `ineligible_reason` on a record exercise fail path (absent `eligible` ⇒ pass in handler).

Example success — **eligible** (`EligibilityResponse`; badge may stay **Registered**):

```json
{
  "eligible": true,
  "application_status": "REGISTERED",
  "reason": null,
  "notified_via": null
}
```

Example success — **not eligible**:

```json
{
  "eligible": false,
  "application_status": "NOT_ELIGIBLE",
  "reason": "Your application did not pass verification.",
  "notified_via": "EMAIL"
}
```

No mock fixture today emits reassessment-permitted metadata (R-A02-11).

## API contracts

### Types

```typescript
import type { ApplicationStatus } from '@lms/types';
import type { NotificationChannel } from '@lms/types';

/** GET eligibility read — canonical in shared/types/eligibility/eligibility.types.ts */
export interface EligibilityResult {
  application_status: ApplicationStatus;
  eligible: boolean;
  reason: string | null;
  notified_via: NotificationChannel | null;
}

export type EligibilityResponse = EligibilityResult;

/** Error bodies map to ErrorEnvelope via toEnvelope */
export interface ApplicantForbiddenError {
  code: 'FORBIDDEN';
  message: string;
}
export interface ApplicantNotFoundError {
  code: 'NOT_FOUND';
  message: string;
}
```

`EligibilityResponse` is declared in `shared/api/response-models/eligibility.response.ts` as an alias of `EligibilityResult`.

Checked: `shared/types/eligibility/eligibility.types.ts:5-13` — canonical `EligibilityResult` fields; no Django student eligibility endpoint (`apps/backend/applicants/urls.py:9-13`).

**Reassessment:** R-A02-11 requires server-driven permission and affordance. No additional request/response types or HTTP rows are defined here; wire shape remains in Open Questions (**Reassessment HTTP contract**).

### HTTP — mock API (runtime consumer)

| Method | Path | Request | Success (200) | Error status | Error body |
|--------|------|---------|---------------|--------------|------------|
| GET | `/api/v1/applicants/eligibility/` | (none; Bearer applicant JWT) | `EligibilityResponse` | 401 | `ErrorEnvelope` (no/invalid token) |
| GET | `/api/v1/applicants/eligibility/` | (none; Bearer applicant JWT) | `EligibilityResponse` | 403 | `ApplicantForbiddenError` |
| GET | `/api/v1/applicants/eligibility/` | (none; Bearer applicant JWT) | `EligibilityResponse` | 404 | `ApplicantNotFoundError` |

Checked: `apps/backend/applicants/urls.py:9-13` — no applicants eligibility route; A-02 runtime consumer is Node mock (R-A02-15).

Observed (mock): `shared/services/test/handlers/applicants.handlers.ts:69-83` — GET 200 `EligibilityResponse`. Observed (mock): `shared/services/test/applicantStore.ts:47-53` — 403/404 on lookup failure; `shared/services/test/testRouter.ts` — 401 without token.

Client network failure is synthesized as `NETWORK_ERROR` without an HTTP status row (`shared/services/request/httpClient.ts`).

### Django alignment (not runtime for A-02 consumer)

| Item | Status |
|------|--------|
| Student apply eligibility HTTP | **Missing** — `apps/backend/applicants/urls.py` lists list/detail/by-user only |
| Applicant `application_status` model field | Exists; no student eligibility evaluation endpoint exposed |
| Target ownership | Applicants module per ADR — evaluation, persistence, reassessment behaviour |

Checked: `apps/backend/applicants/urls.py:9-13` — no eligibility route; consumer remains Node mock until parity is specified (Open Questions).

## Split

Status: Not split

**Retired IDs:** requirement number **14** (formerly user/password boundary) — merged into **R-A02-16** at split review; active ID sequence skips 14.

## Not split because

A-02 is one student screen at `/apply/eligibility`: applicant-session guard, automatic eligibility read, loading and error retry, eligible vs not eligible presentation, optional server-permitted reassessment affordance, and continue to Create Password on pass. Requirements **R-A02-01**–**R-A02-13** and **R-A02-15**–**R-A02-17** (requirement number **14** retired; behaviour merged into **R-A02-16**) share one route, one eligibility read contract, and one state machine; none can ship as a smaller releasable unit without a broken half-flow (e.g. pass UI without read, or read without outcomes). Reassessment and not-eligible paths are states on the same surface, not separate merge units. Programme-policy and Django-parity rows in Open Questions do not require physical spec splits.