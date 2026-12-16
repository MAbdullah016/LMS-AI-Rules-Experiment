# Applicant journey contract (target)

> **Status:** Product contract for the ADR-aligned apply journey — **not** a screen specification.  
> **Normative architecture:** [adr-applicant-lifecycle-user-after-eligibility.md](../architecture/adr-applicant-lifecycle-user-after-eligibility.md) (accepted; U-1–U-6 resolved).  
> **Current implementation evidence:** [A-0J-apply-journey-archaeology.md](./A-0J-apply-journey-archaeology.md).  
> **Frozen screen:** [A-01-register.md](../screens/student/A-01-register.md) — requirements and tasks are **not** altered by this contract.

This document defines **target** journey order, session rules, progress, guards, ownership, and **Mock vs Django alignment expectations**. Wire contracts for new endpoints are **proposed** until screen specs and implementation land.

---

## 1. Target journey (seven apply steps)

| # | Step | Primary surface | Typical route |
|---|------|-----------------|---------------|
| 1 | Registration | Apply shell | `/apply/register` (**A-01** — frozen) |
| 2 | Eligibility | Apply shell | `/apply/eligibility` (**A-02**) |
| 3 | Create Password | Apply shell | `/apply/create-password` (**A-03**) |
| 4 | Login | Shared sign-in (apply-specific rules **A-04**) | `/sign-in` |
| 5 | Needs Assessment | Apply shell | `/apply/needs-assessment` (**A-05**) |
| 6 | Placement | Apply shell | `/apply/placement` (**A-06**) |
| 7 | Enrolment Confirmation | Apply shell | `/apply/enrol` (**A-07**) |

After step 7 succeeds, the User role becomes **`LEARNER`** (enrolment confirmation — U-1). Learner orientation/courses follow **existing** student portal rules for `LEARNER` (outside this contract’s apply scope).

**Stepper:** The apply shell **must** present these **seven** steps in this order (replacing the legacy six-step list that places Create password after Enrol). Step 4 (**Login**) is a first-class step even though the page lives on `/sign-in`.

---

## 2. Session contexts (U-2)

### 2.1 Pre-login Applicant session

| Rule | Detail |
|------|--------|
| **When** | After successful **A-01** registration until User session replaces it after **A-04** login |
| **Credential** | Server-issued applicant session (mock: `auth.kind === 'applicant'`) |
| **Allowed** | Eligibility, Create Password submit (only when server records eligibility **pass**), reassessment flows when product defines them |
| **Forbidden** | User-login-only surfaces; trusting client-supplied `applicant_id` |
| **No User row** | Registration and eligibility **fail** do **not** create Users (U-5) |

### 2.2 Post-login User session

| Rule | Detail |
|------|--------|
| **When** | After **A-04** login with role **`APPLICANT`** |
| **Credential** | Authentication User access/refresh |
| **Applicant lookup** | **Applicants** resolves linked Applicant by authenticated **`user_id`** — never client `applicant_id` |
| **Allowed** | Progress read, Needs Assessment → Placement → Enrolment while role **`APPLICANT`** |
| **Handoff** | Client **replaces** applicant session with User session; **one** authoritative session for apply APIs |

### 2.3 Authentication module boundary

- **Authentication** establishes identity and issues tokens.  
- **Authentication does not own** application progress, eligibility outcomes, or enrolment state.

---

## 3. Account creation and linking (U-3, U-4)

On **Create Password** submit after eligibility **pass**:

1. **Authentication** validates password.  
2. **Authentication** coordinates **`CreateUserUseCase`** (**Users**) — User with role **`APPLICANT`**.  
3. **Authentication** stores credential (single mechanism; no parallel password store).  
4. **Applicants** links existing Applicant to `user_id` (nullable FK before link).  

**Not in scope for apply:** Reusing unchanged **`PASSWORD_SETUP`** / `auth/create-password/` for applicants without an existing User (ADR §4.5).

---

## 4. Progress and navigation (U-6)

### 4.1 Proposed endpoint (not implemented)

| Attribute | Value |
|-----------|--------|
| **Path** | `GET /api/v1/applicants/me/progress/` |
| **Owner** | **Applicants** |
| **Auth** | User session required |
| **Resolution** | Applicant by `user_id` from token |
| **Response (minimum, proposed)** | `application_status`, `completed_steps`, `next_step` |

Illustrative example (not final contract) — see ADR §7.2.

### 4.2 Client rules

- After **A-04** login, apply resume **must** use the progress endpoint (when implemented), not client recomputation of the journey.  
- **`ApplyFlowService`** may cache server fields for the stepper but **must not override** `next_step`.  
- **Student portal** routes to apply steps according to **`next_step`** (e.g. needs assessment after eligibility + password + login complete).

---

## 5. Target guard model (expectations for specs)

Guards **today** (`apply.guards.ts`) are **legacy** — specs will define target behaviour. Direction:

| Route segment | Target principal | Target gate (conceptual) |
|---------------|------------------|---------------------------|
| Register | Public | — |
| Eligibility, Create Password | Pre-login Applicant | Valid applicant session; Create Password only if eligible |
| Needs Assessment, Placement, Enrol | Post-login User **`APPLICANT`** | User bearer + server progress / stage rules |
| Sign-in (apply) | Public → User | Shared auth; **A-04** adds apply resume |

Specs must not assume enrolment-in-memory guards (`enrolledGuard` / `accountGuard`) survive unchanged.

---

## 6. Module ownership

| Module | Owns |
|--------|------|
| **Applicants** | Registration (eventually), eligibility + reassessment **behaviour**, assessment/placement/enrol **application** state, progress read model, Applicant→User **link** |
| **Users** | User identity, profile, **role** (`APPLICANT` at creation; `LEARNER` after enrol confirmation via use case) |
| **Authentication** | Password policy, hashing, credentials, login/refresh/logout; **coordinates** User creation at apply password submit |
| **Student portal** | Presentation, routing, handlers — **must not** override server eligibility or progress |

**Cross-module rule:** No ORM imports across Django apps; use cases / application interfaces only (ADR §3, `users-architecture.md`).

---

## 7. Mock API runtime vs Django alignment

Specs for **A-02–A-07** **must** separate:

1. **Runtime consumer (mock)** — what `npm run student:dev` uses during slice delivery.  
2. **Django alignment** — target contracts, gaps, and ADR migration notes — **not** claiming Django implements apply lifecycle HTTP APIs until it does.

| Milestone | Mock (current → target) | Django (current → target) |
|-----------|------------------------|---------------------------|
| Register | Applicant only + applicant JWT (**A-01** ships mock register) | User+Applicant at register → **Applicant only** (ADR §8) |
| Eligibility | `GET …/eligibility/`; applicant token | **No** public apply eligibility API → Applicants-owned API |
| Create Password | `POST …/applicants/password/` after **ENROLLED**, creates **LEARNER** | `auth/create-password/` token flow for **existing** User → **apply** account+password use case (ADR §4.5) |
| Progress | **Absent** → `GET …/me/progress/` with User auth | **Absent** → same proposed contract |
| Assessment / placement / enrol | Applicant JWT handlers exist | **Not implemented** on `applicants/` URLs |
| Role at enrol | Enrol does not update `users.json` role | Users use case on enrol confirmation (target) |
| Applicant.user FK | Optional `user_id` on json record | Required FK → **nullable** until link (ADR U-4) |

**Registration Django app:** Remains mounted; **no** delete/move in this programme (ADR §9).

---

## 8. Eligibility programme policy (explicitly unresolved)

The contract and ADR **do not** define:

- Attempt limits or cooldowns  
- Which fields may be corrected before reassessment  
- Final rejection rules  
- Dedicated reassessment HTTP shape  

**A-02** specs must reference server-enforced policy and list these as **Open Questions** without inventing values.

---

## 9. A-07: Role promotion and client session (investigation mandate)

When enrolment confirms, **Users** applies **`APPLICANT` → `LEARNER`** (Applicants orchestrates). **A-07** must document:

- **Observed** mock/Django/auth client behaviour (see archaeology §8).  
- **Target** product behaviour for the signed-in applicant finishing enrol.  
- **Options** only where archaeology leaves a gap (e.g. re-login, refresh payload extension, enrol response including role, explicit session patch) — **no assumption** that refresh alone updates role until verified in implementation specs.

---

## 10. Screen specification programme

| Ref | Document (planned) | Depends on |
|-----|-------------------|------------|
| **A-01** | `docs/screens/student/A-01-register.md` | — (**frozen**) |
| **A-02** | `docs/screens/drafts/student/A-02-eligibility-draft.md` → canonical | A-01 handoff, this contract §1–2, archaeology §5.1 |
| **A-03** | `…/A-03-create-password-draft.md` | A-02 pass, §3 |
| **A-04** | `…/A-04-apply-sign-in-progress-draft.md` | A-03, §2–4 (shared sign-in preserved) |
| **A-05** | `…/A-05-needs-assessment-draft.md` | A-04, §4 |
| **A-06** | `…/A-06-placement-draft.md` | A-05 |
| **A-07** | `…/A-07-enrolment-confirmation-draft.md` | A-06, §9, U-1 |

### Phase 0c (required next, after contract approval)

For each **A-02…A-07**: evidence-based **draft** (not full EARS spec) under `docs/screens/drafts/student/`, citing archaeology sections and code paths — input to `/run-requirements`.

### Phase 1+ (not started)

`/run-requirements` in order **A-02 → A-07**; then design, decompose, tasks. **Do not** run on this contract file or on **A-01**.

---

## 11. Related documents (maintenance)

| Path | Role |
|------|------|
| `docs/screens/INDEX.md` | Add rows when canonical specs exist |
| `docs/context-registry/auth.md`, `data-model.md` | Update during implementation |
| `docs/WALKTHROUGH.md` | Update when journey ships |

---

*Document path: `docs/product/applicant-journey-contract.md`.*