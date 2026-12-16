# ADR — Applicant lifecycle: User account at Create Password (after Eligibility)

| Field | Value |
|-------|--------|
| **Status** | Accepted (product decision — awaiting implementation) |
| **Date** | 2026-12-16 |
| **Decision** | Option 2 — **User account and password are created together** when the applicant **submits a password** after **passing Eligibility** (passing Eligibility alone does **not** create a User). Initial role **`APPLICANT`** until **Enrolment Confirmation**, then **`LEARNER`**; Applicant record exists first; resume at Needs Assessment after login. |
| **Related** | [users-architecture.md](./users-architecture.md), `docs/context-registry/backend.md`, `docs/context-registry/auth.md`, `docs/context-registry/data-layer.md` |

This record describes **proposed target behaviour** and migration from **existing** Django and mock implementations. It does not supersede shipped screen specs (e.g. `docs/screens/student/A-01-register.md`) until those are revised through the AI Rules workflow.

---

## 1. Context and current architectural problem

### 1.1 Product intent

The practice platform needs a single applicant journey:

1. Applicant Registration  
2. Eligibility  
3. Create Password  
4. Login  
5. Needs Assessment  
6. Placement  
7. Enrolment Confirmation  

After login, the applicant must **resume at Needs Assessment** using **persisted server-side** application progress, not restart from Register.

### 1.2 Existing frontend journey (mock-first dev)

**Existing** routes and copy (`apps/student-portal/src/app/app.routes.ts`, `docs/WALKTHROUGH.md`, `shared/utils/constants/apply-steps.ts`):

Register → Eligibility → Needs assessment → Placement → Enrol → **Create password** → **Sign in** (outside apply).

**Existing** session model:

- `registerApplicant` stores an **APPLICANT** JWT in `tokenStore` (`shared/services/handlers/applicantHandler.ts`).
- Later apply steps use `applicantSessionGuard` (`apps/student-portal/src/app/features/apply/apply.guards.ts`).
- `ApplyFlowService` holds UI step/status in memory and **resets on refresh** except where the applicant token still identifies the record (`apps/student-portal/src/app/features/apply/apply-flow.service.ts`).
- **No** post-login resume into the apply flow; sign-in sends **LEARNER** users to orientation/courses (`shared/features/auth/sign-in/sign-in.component.ts`, `apps/student-portal/src/app/app.config.ts`).

### 1.3 Existing backend split (Django)

| Module | **Existing** responsibility |
|--------|------------------------------|
| `apps/backend/registration/` | Public `POST /api/v1/register/applicant/` (`registration/urls.py`, `registration/views/registration.py`). |
| `apps/backend/applicants/` | Applicant CRUD APIs only (`applicants/urls.py`); model `Applicant` with **required** `OneToOneField` to `users.User` (`applicants/models/applicant.py`). |
| `apps/backend/users/` | User identity and profile (`AUTH_USER_MODEL`). |
| `apps/backend/user_authentication/` | Login, tokens, `POST /api/v1/auth/create-password/` (setup-token flow — `user_authentication/domain/application/usecases/create_password.py`). |

**Existing problem — registration creates User too early:**  
`registration/operations/registration.py` calls `UserOperations.create_user` and `ApplicantOperations.create_applicant` in one transaction at **registration**, contradicting the selected lifecycle.

**Existing problem — lifecycle APIs not on Applicants (Django):**  
Eligibility, assessment, placement, and enrol exist only in the **mock** router (`shared/services/test/handlers/*.ts`), not as Django views under `applicants/`.

**Existing problem — module duplication:**  
Registration is a separate Django app with its own entity, repositories, and activity module code (`activity/activity_manager/activity_constants.py` → `MODULE_MAPPING["registration"]`), while application progression logically belongs with **Applicants**.

### 1.4 Existing mock API lifecycle

| Stage | **Existing** behaviour | Reference |
|-------|------------------------|-----------|
| Register | Public POST; applicant row in `backend/applicants.json`; **APPLICANT** JWT; **no** row in `backend/users.json` | `shared/services/test/handlers/applicants.handlers.ts`, `applicantHandler.ts` |
| Eligibility → Enrol | Applicant-token endpoints under `/api/v1/applicants/*` | `eligibilityHandler.ts`, `assessmentHandler.ts`, `placement.handlers.ts`, `enrolment.handlers.ts` |
| Create password | **`ENROLLED` only**; creates **LEARNER** in `users.json` | `shared/services/test/handlers/account.handlers.ts` |
| Create password URL | Angular: `API_URL.AUTH.CREATE_PASSWORD` → `/api/v1/applicants/password/` | `shared/services/api_url.ts` |

**Existing problem:** User creation and password are **after enrolment**, not after eligibility. Guards (`accountGuard`, `enrolledGuard`) encode that order.

### 1.5 Why an ADR is needed

- **Two tracks** (mock + Django) disagree with each other and with the target journey.  
- **Cross-cutting** concerns (who creates User, when password is allowed, how resume works) span Applicants, Users, Authentication, Angular routes, and handlers.  
- **Incremental** consolidation of `registration` into `applicants` must not break Clean Architecture boundaries already used in `users` and `user_authentication`.

---

## 2. Selected decision and rationale

### 2.1 Decision (Option 2)

- **No User account at Registration, at Eligibility alone, or on Eligibility failure** (U-5 — §4.7). Persist an **Applicant** record and evaluate eligibility under the pre-login Applicant session.  
- **User and password together:** on **Create Password** submission after eligibility pass, **Authentication** validates the password, coordinates **User** creation via **Users** (`CreateUserUseCase`, role **`APPLICANT`**), hashes and stores the credential, then **Applicants** links the Applicant to that User (§4.5–4.6).  
- **Authentication** owns credentials and **login / tokens**; **do not** use the prior **`PASSWORD_SETUP`**-first flow for this journey (§4.5 — superseded).  
- **After login**, **Applicants** exposes **`GET /api/v1/applicants/me/progress/`** (proposed — §7.2); the client navigates per **`next_step`**.  
- **User role** remains **`APPLICANT`** from User creation through password, login, Needs Assessment, and Placement; **`LEARNER`** only after successful **Enrolment Confirmation** (see §4.4).  
- **Two authentication contexts** — pre-login Applicant session vs post-login User session — are distinct (see §6.3–6.4; U-2 resolved).  
- **Registration** Django app remains until migration is complete; responsibilities **move incrementally** into Applicants.

### 2.2 Rationale

- Separates **application data** (Applicants) from **identity and credentials** (Users + Authentication), matching existing project layering (`users-architecture.md` §12).  
- Enables **login before** assessment/placement/enrol while keeping a **single persisted application** on the server.  
- Avoids anonymous continuation after eligibility when password and auditability are required.  
- Aligns mock and Django on a **defined lifecycle** without forcing a big-bang delete of `registration/`.

---

## 3. Target module responsibilities

### 3.1 Applicants module (proposed)

**Owns:**

- Registration (eventually absorbed from `apps/backend/registration/`).  
- Eligibility evaluation, **result persistence**, permitted corrections, and **reassessment** (policy-controlled — §4.7).  
- Needs Assessment, Placement, **Enrolment Confirmation** (application rules and persistence).  
- **Application status** and **progress** (current step, completed stages, domain fields), including the **proposed** read model exposed at **`GET /api/v1/applicants/me/progress/`** (§7.2 — U-6; **not implemented**).  
- **Applicant** aggregate / record lifecycle before and after User exists.  
- **Determining** when enrolment is confirmed (application reached the confirmed state).

**Must:**

- Use **Users** and **Authentication** only through **existing-style application interfaces and use cases** (same pattern as `user_authentication` → `GetUserUseCase`, `CreateUserUseCase`, and role updates via the same application-layer pattern as `PutUserUseCase` or an equivalent Users use case).  
- **Request** User role transition **`APPLICANT` → `LEARNER`** through Users use cases after enrolment confirmation succeeds — **not** by updating the User ORM model or role field directly.  
- **Own** linking the existing **Applicant** record to the **User** created during successful password submission (§4.6); **not** create User at eligibility-only milestone.  
- **Not** import `users.models`, `user_authentication.models`, or other modules’ ORM layers.

**Must not:**

- Decide eligibility or **application progress / `next_step`** on the **client** — the student portal **must** follow **server-persisted** outcomes (§4.7, §7.2).  

**Must not own:**

- Password validation, hashing, storage, or login token issuance (Authentication).  
- Direct User creation on eligibility pass (or fail) without password submission.  
- Generic user profile administration unrelated to the apply journey (Users).

### 3.2 Users module (proposed)

**Owns:**

- User identity, profile fields, and **role assignment / role updates**.  
- **Creating the User account** when **Authentication** coordinates creation (after eligible applicant submits password) with initial role **`APPLICANT`** — via **`CreateUserUseCase`** or successor.  
- **Applying** role change to **`LEARNER`** when Applicants requests it after successful enrolment confirmation.  
- User entity and role persistence; **`Applicant.user` FK** lives on the Applicant model but **linking** is an **Applicants** application operation (§4.6), not another module’s ORM write to Applicant rows.

### 3.3 Authentication module (proposed)

**Owns:**

- **Password validation** (policy), **hashing**, and **credential storage** for the apply journey.  
- **Coordinating User creation** through **Users** application use cases when an **eligible** applicant submits a password — **User and credential created in one logical operation** (§4.5).  
- Login, logout, refresh, forgot/reset password (existing flows).  
- Issuing and validating **sessions/tokens** after login.

**May adapt (implementation — not decided in this ADR):**

- **Existing** **`CreatePasswordUseCase`** (`create_password.py`) assumes a **pre-existing User** and **`PASSWORD_SETUP`** token — **not** sufficient unchanged for the selected flow. Preserve Authentication ownership; **evaluate** extending that use case or adding an **account-creation** use case (e.g. register-applicant-user + password) under `user_authentication`, still calling **`CreateUserUseCase`**.

**Retained for other flows (existing):**

- **`PASSWORD_SETUP`** / `auth/create-password/` for scenarios where a User already exists (e.g. staff onboarding) — **not** the apply post-eligibility path unless a future decision reintroduces tokens.

**Must not own:**

- Applicant linking, eligibility, or application progress (Applicants).  
- User role updates at enrol (requested by Applicants via Users use cases).

---

## 4. Applicant-to-User relationship and account creation lifecycle

### 4.1 States (proposed, logical)

| Phase | Applicant record | User account | User role (proposed) | Can access apply APIs |
|-------|------------------|--------------|----------------------|------------------------|
| After registration | Yes | **No** | — | Pre-login applicant principal (see §6) |
| After eligibility **fail** | Yes; **failed result persisted** | **No** | — | Pre-login; **no** Create Password; correction/reassess per programme policy (§4.7) |
| After eligibility pass | Yes | **No** | — | Pre-login; eligible to reach Create Password |
| After password submit (success) | Yes, **linked** to User | **Created**; password stored | **`APPLICANT`** | Pre-login session until login (§6.4) |
| After login | Yes | Yes | **`APPLICANT`** | Post-login user session (see §6) |
| Needs Assessment → Placement | Yes | Yes | **`APPLICANT`** | Post-login; progress from Applicants |
| After enrolment confirmation | Yes | Yes | **`LEARNER`** | Apply complete; learner surfaces (orientation/courses per product) |

### 4.2 **Existing** vs **proposed** creation timing

| Event | **Existing Django** | **Existing mock** | **Proposed** |
|-------|---------------------|-------------------|--------------|
| Registration | User + Applicant | Applicant only (+ applicant JWT) | **Applicant only** (+ pre-login principal) |
| Eligibility pass | N/A (no Django API) | Status update only | **No User**; eligibility flag / status only |
| Eligibility fail | N/A (no Django API) | Status update only | **No User**; **no** password APIs; failed state persisted; reassessment policy-controlled (§4.7) |
| Create Password submit | **Existing** `CreatePasswordUseCase` expects existing User + token | After **ENROLLED**, `POST /applicants/password/` creates **LEARNER** (**existing** mock) | **Only after eligibility pass** — Auth validates password → Users `CreateUserUseCase` → Auth stores hash → Applicants links (§4.5–4.6) |
| Login | `auth/login/` | `auth/login/` → LEARNER | **Authentication**; role **`APPLICANT`** until enrol (§4.4) |
| Enrolment confirmation | N/A (mock only) | N/A | **Applicants** confirms enrolment, then **Users** role → **`LEARNER`** |

### 4.3 Applicant before User (proposed)

- Applicant is the **system of record** for application fields (CNIC, segment, answers, placement, enrolment).  
- `Applicant.user` / `user_id` is **nullable** until **successful password submission** creates User and Applicants links (U-4 — schema migration required; **existing** Django model requires `user` FK).

### 4.4 User role lifecycle (resolved — U-1)

**Product decision (proposed target):**

1. User account is created when the applicant **submits a password** after **passing Eligibility** (not on eligibility alone).  
2. **Initial role** is **`APPLICANT`** (`user_role` / wire `UserRole` — align with `shared/types/user/user.types.ts`).  
3. Role remains **`APPLICANT`** during **Create Password**, **Login**, **Needs Assessment**, and **Placement**.  
4. After **Enrolment Confirmation** succeeds, role changes **`APPLICANT` → `LEARNER`**.

**Trigger:** Successful **Enrolment Confirmation** in the **Applicants** module (application status and enrolment state reflect confirmed enrolment). That operation is the business moment when the application lifecycle is complete enough to treat the person as a learner for sign-in routing and downstream portals.

**Architectural ownership:**

| Concern | Owner | Rule |
|---------|--------|------|
| Enrolment confirmation | **Applicants** | Owns the operation and persisted application/enrolment state. |
| Role update | **Users** | Owns User role field; applies change only via Users use cases. |
| Orchestration | **Applicants** | After enrolment confirms, calls Users application-layer use case (e.g. **`PutUserUseCase`** / role update boundary — exact use case named at implementation) with **`LEARNER`**; **must not** touch `users.models` or role ORM. |

**Consistency:** Enrolment confirmation and role transition must be designed as one logical outcome — e.g. single Applicants application transaction that commits enrolment state then invokes Users role update, with a defined failure mode if role update fails (retry, compensating action, or blocking confirmation response). Avoid **partial success** (enrolment recorded as confirmed while User role remains `APPLICANT`, or role changed without confirmed enrolment).

**Contrast with existing mock:** `account.handlers.ts` creates a **LEARNER** in `users.json` at create-password after **ENROLLED** — **existing** behaviour; **proposed** creates User with **`APPLICANT`** at password submit after eligibility and promotes to **`LEARNER`** at enrolment confirmation.

### 4.5 Combined account and password creation (resolved — U-3, revised)

**Confirmed decision:** **User account and password are created together** after the applicant **passes Eligibility** and **submits a password**. Passing Eligibility **alone** must **not** create a User.

**Supersedes (ADR revision):** An earlier draft of this ADR re-used **`PASSWORD_SETUP`** + **`CreatePasswordUseCase`** unchanged. That mechanism **requires an existing User** (`get_valid_user_id(token, "PASSWORD_SETUP")` in **existing** `create_password.py`). It is **not** valid for the selected flow. **Token delivery is not applicable** to direct password submission unless a future secure use case reintroduces it.

**Target lifecycle (proposed):**

1. **Registration** — Applicants creates Applicant; **no User**.  
2. **Eligibility** — Applicants evaluates; **no User**.  
3. **Create Password** — Applicant submits password (pre-login Applicant session identifies the record).  
4. **Authentication** validates password input.  
5. **Authentication** coordinates **`CreateUserUseCase`** (Users) — User created with role **`APPLICANT`**.  
6. **Authentication** hashes and stores credential against that User (single credential mechanism — **no** second password store).  
7. **Applicants** links existing Applicant to the new `user_id` (§4.6).  
8. **Login** — normal Authentication login flow.  
9. Role **`APPLICANT`** through Needs Assessment and Placement (U-1).  
10. **Enrolment Confirmation** — Applicants requests **`LEARNER`** role via Users use case.

**Architectural ownership:**

| Module | Responsibility |
|--------|------------------|
| **Applicants** | Applicant data, eligibility, application lifecycle, **Applicant→User link** after successful account creation. |
| **Users** | User identity, profile, **role** (`APPLICANT` at creation; **`LEARNER`** on Applicants’ request at enrol). |
| **Authentication** | Password validation, hashing, credential storage, **may coordinate** `CreateUserUseCase`, login. |

**Implementation direction (proposed, not coded here):**

- Preserve **Authentication** ownership of credentials.  
- **Evaluate** adapting **`CreatePasswordUseCase`** or introducing an **account-creation** use case under `user_authentication` that orchestrates **Users** + credential write in one application transaction.  
- **Do not** assume **`PASSWORD_SETUP`** token is required for apply Create Password.  
- **Do not** introduce a parallel password storage path.

**Transaction boundaries, partial failure, idempotency (requirements):**

| Concern | Requirement |
|---------|-------------|
| **Atomicity** | User creation, credential persistence, and Applicant linking must not leave inconsistent state without a defined outcome (success vs retryable error). Prefer one orchestrated application flow with clear commit order: typically **User + credential** under Authentication coordination, then **Applicants link**, or a single distributed transaction pattern the codebase already supports. |
| **Partial failure** | If User is created but link fails, or credential fails after User create, define **compensation or retry** — no orphaned Users without Applicant link for the same journey; no linked Applicant without working credential for login. |
| **Duplicate submission** | Create-password endpoint must be **idempotent** for the same eligible Applicant session (repeat submit does not create duplicate Users). |
| **Duplicate User** | Guard against duplicate User for same Applicant (e.g. CNIC/email uniqueness via Users validation). |

**Mock API alignment (migration requirement):** **Existing** `POST /api/v1/applicants/password/` (`account.handlers.ts`) creates **LEARNER** after enrol without **`PASSWORD_SETUP`**. Target mock must implement the **combined** post-eligibility account+password contract aligned with Django Authentication/Applicants (exact path and body TBD in implementation specs) — **not** a copy of **existing** `auth/create-password/` token shape.

### 4.6 Applicant–User linking (resolved — U-4)

**Decision:** Link Applicant to User **during** successful password submission flow — after Authentication/Users create the User and Authentication stores the credential, **Applicants** sets the association (`Applicant.user` / `user_id`).

| Rule | Detail |
|------|--------|
| **Before link** | `Applicant.user` **nullable** (no User at registration or eligibility-only). |
| **Owner of link** | **Applicants** (application use case updating Applicant aggregate). |
| **Trigger** | Success of coordinated account+password creation (§4.5). |
| **Idempotency** | Re-entrant link for same `applicant_id` + `user_id` must not double-create User. |
| **Authorization** | Link allowed only for Applicant that passed eligibility and is identified by pre-login session or verified server-side state — **not** client-supplied `applicant_id` alone on post-login paths. |

### 4.7 Failed Eligibility, correction and reassessment (resolved — U-5)

**Decision:** **Failed Eligibility does not create a User** and does **not** permit password creation. **Authentication** and **Users** are **not** involved until Eligibility **passes** and the applicant **submits a password** (§4.5).

| Outcome | Applicant record | User | Password / Auth / Users |
|---------|------------------|------|-------------------------|
| **Eligibility fail** | Remains in **Applicants**; **eligibility result persisted** (including repeated fails) | **None** | **Not permitted** |
| **Subsequent pass** | Updated eligibility state | **None** until Create Password submit | Create Password allowed when server records pass |
| **Subsequent fail again** | **Failed state remains / updated** per evaluation | **None** | **Not permitted** |

**Ownership:**

| Module | Responsibility |
|--------|----------------|
| **Applicants** | Eligibility evaluation, result persistence, rules for **permitted correction** of application data, and **reassessment** attempts. |
| **Authentication / Users** | **Out of scope** until eligibility pass + password submit. |
| **Frontend** | **Must not** independently decide eligibility or bypass backend result (routing/guards reflect **server** eligibility state). |

**Reassessment:** Applicants may allow the applicant to correct **permitted** information and **attempt Eligibility again**, subject to the **programme’s eligibility policy**. A later **pass** unlocks Create Password; a later **fail** records failure again — still **no User**.

**Programme policy (not unlimited by default):** Attempt **limits**, **cooldown** periods, which fields may be corrected, and **final rejection** conditions are **programme-specific**. They are **not** defined in this ADR — see §10.4 (**Eligibility programme policy**).

---

## 5. Cross-module interaction sequence

### 5.1 Sequence diagram (proposed path — eligibility branch + happy path)

```mermaid
sequenceDiagram
  autonumber
  participant UI as student-portal
  participant App as Applicants module
  participant Usr as Users module
  participant Auth as user_authentication
  participant Mock as Mock API / handlers

  Note over UI,Mock: Phases 1–2 — pre-login applicant principal

  UI->>Mock: POST register/applicant (public)
  Mock->>App: persist Applicant (proposed: Applicants use case)
  App-->>UI: applicant session / token (pre-login)
  UI->>Mock: GET applicants/eligibility (authenticated as applicant)
  Mock->>App: run eligibility; persist result
  alt Eligibility failed (U-5)
    App-->>UI: not eligible — no User; no Create Password
    Note over App,Auth: Users and Authentication not involved
    UI->>Mock: correct permitted fields + reassess (programme policy)
    Mock->>App: re-run eligibility; persist pass or fail
  else Eligibility passed
    App-->>UI: eligible
    Note over UI,Auth: No User yet; UI routes to Create Password
    UI->>Mock: POST create account + password (pre-login applicant session)
    Mock->>Auth: validate password; coordinate account creation
    Auth->>Usr: CreateUserUseCase (role APPLICANT)
    Usr-->>Auth: user_id
    Auth->>Auth: hash and store credential (single mechanism)
    Auth->>App: notify or return user_id for link
    App->>App: LinkApplicantToUser — idempotent; nullable FK until set
    App-->>Auth: link confirmed
    Auth-->>UI: success
    Note over UI,Auth: Login — role stays APPLICANT
    UI->>Auth: POST /api/v1/auth/login/
    Auth-->>UI: User session access/refresh (role APPLICANT)
    UI->>UI: replace pre-login Applicant session with User session only (§6.4)
    Note over UI,App: Phase 5–7 — post-login User auth context (role APPLICANT)
    UI->>Mock: GET /api/v1/applicants/me/progress/ (User bearer)
    Note over Auth: Authentication validates identity only — does not own progress
    Mock->>App: Applicants progress use case
    App->>App: resolve Applicant by authenticated user_id — no client applicant_id
    App->>App: load persisted state; compute next incomplete step
    App-->>UI: application_status, completed_steps, next_step (proposed schema)
    UI->>UI: navigate per next_step (e.g. /apply/needs-assessment)
    UI->>Mock: POST applicants/assessment, GET placement
    UI->>Mock: POST applicants/enrol (enrolment confirmation)
    Mock->>App: confirm enrolment; persist application state
    App->>Usr: Users use case — role APPLICANT to LEARNER
    Usr-->>App: role updated
    App-->>UI: enrolment success (LEARNER)
  end
```

*In Django target state, “Mock” steps become Applicants HTTP views with the same contracts; Users and Authentication remain separate apps.*

### 5.2 Interaction rules (proposed)

| From | To | Mechanism (project convention) |
|------|-----|--------------------------------|
| Applicants | Users | Role update after enrol (e.g. **`PutUserUseCase`**); **does not** call `CreateUserUseCase` directly at eligibility — **Authentication coordinates** User creation at password submit (§4.5) |
| Applicants | Authentication | **Link** Applicant after successful coordinated account+password; eligibility/progress APIs; **no** password hash or credential ORM in Applicants |
| Authentication | Users | **`CreateUserUseCase`** when coordinating apply account creation (role **`APPLICANT`**) — same pattern as other modules |
| UI | Applicants | Handlers in `shared/services/handlers/` → public or authenticated applicant/user APIs |
| UI | Authentication | Account+password submit (contract TBD — **not** assumed to be token-based **`auth/create-password/`**); **`POST auth/login/`** |
| Pre-login APIs | Applicants / mock router | **Applicant session** only — register, eligibility, reassessment; Create Password gated on **pass** (§4.7) |
| Post-login APIs | Applicants | **User session** only — e.g. **`GET /api/v1/applicants/me/progress/`** (§7.2); resolve Applicant via `user_id`; **no** client `applicant_id` |

**Explicit non-goal:** Introduce new gateway/contract frameworks not already present in `apps/backend/` (no new architectural pattern beyond use-case + repository style documented in `users-architecture.md`).

---

## 6. Pre-login Applicant session and post-login User authentication

### 6.1 **Existing** pre-login (mock)

- `issueTokenPair('applicant', applicant_id)` in mock router (`shared/services/test/handlers/applicants.handlers.ts`).  
- `tokenStore` session: `user.role === 'APPLICANT'` (`applicantHandler.ts`).  
- `lookupApplicant` requires `auth.kind === 'applicant'` (`shared/services/test/applicantStore.ts`).  
- Guards: `isApplicant()` in `apply.guards.ts`.

### 6.2 **Existing** post-login

- Login via `shared/services/handlers/authHandler.ts` → mock `auth.handlers.ts` / Django `LoginView`.  
- **LEARNER** (and other roles) use different guards (`learner.guards.ts`, `orientation.guards.ts`).  
- Applicant JWT path is **not** reused after login in **existing** code.

### 6.3 Two authentication contexts (resolved — U-2)

**Decision:** Pre-login **Applicant** authentication and post-login **User** authentication are **two distinct contexts**. Do **not** assume identical claims, guards, or permission checks between them.

#### Pre-login Applicant session (proposed)

| Attribute | Rule |
|-----------|------|
| **Issued** | After successful **Applicant Registration** (before User account exists). |
| **Principal** | Server-bound to **one** `applicant_id` in the credential (mock: `auth.kind === 'applicant'` — **existing** pattern in `applicantStore.lookupApplicant`). |
| **Permitted operations** | Registration follow-up, **Eligibility** (including reassessment after fail — §4.7), and **Create Password** submit **only when server records eligibility pass** (§4.5). |
| **Forbidden** | Other applicants’ records; **User** session APIs (login until account exists; learner/admin surfaces). |
| **Client proof** | **Must not** treat a client-supplied `applicant_id` as proof of ownership — only the server-issued Applicant session. |

#### Post-login User session (proposed)

| Attribute | Rule |
|-----------|------|
| **Precondition** | Eligibility passed; **Authentication** coordinated **User + credential** creation and **Applicants** linked Applicant (§4.5–4.6); applicant **logged in** via normal login. |
| **Issued** | Normal authenticated **User** session (access/refresh) from **Authentication** — same family as staff/learner login, with role **`APPLICANT`** until enrol. |
| **Applicant resolution** | **Applicants** resolves the linked Applicant via **user_id** from the authenticated User session (e.g. progress use case behind **`GET /api/v1/applicants/me/progress/`** — §7.2), **not** from client `applicant_id`. |
| **Permitted operations** | **`GET /api/v1/applicants/me/progress/`** (proposed); Needs Assessment through **Enrolment Confirmation** while role remains **`APPLICANT`**. |
| **Isolation** | Authenticated User may access **only** the Applicant record linked to that `user_id`. |

#### Comparison (proposed)

| Aspect | Pre-login Applicant context | Post-login User context |
|--------|----------------------------|-------------------------|
| **Credential** | Applicant registration session / JWT | User access token (Authentication) |
| **Claims** | **Not required** to match User token shape | `user_id`, role **`APPLICANT`** (until §4.4 promotion) |
| **Guards / server checks** | **Separate** implementation per context | **Separate** — post-login endpoints use User bearer only |
| **Apply steps** | Register, Eligibility, Create Password | Login; Needs Assessment → Placement → Enrol (then **`LEARNER`**) |

### 6.4 Session transition and security (proposed)

**Transition (pre-login → post-login):**

1. User completes password setup and **login** (Authentication).  
2. Client **replaces** the pre-login Applicant session with the **User** session in `tokenStore` (or equivalent) — **do not** treat both as simultaneously authoritative for apply APIs.  
3. Subsequent apply calls use **User** bearer only; Applicants resolves Applicant server-side.  
4. Client calls **`GET /api/v1/applicants/me/progress/`** (proposed) and navigates per returned **`next_step`** — **must not** override server progress (§7.2).

**Security and architectural requirements:**

- **No** shared guard or permission matrix implied between Applicant JWT and User token without explicit design per context.  
- **No** trust of client-supplied `applicant_id` on post-login routes (including progress).  
- **No** client-side recomputation of **`next_step`** or **`completed_steps`** that contradicts Applicants (§7.2).  
- **Enforce** one Applicant row per authenticated User for apply data access.  
- **Role** remains **`APPLICANT`** after login until **Enrolment Confirmation** promotes to **`LEARNER`** (U-1) — auth context is User, role is still apply-phase.  
- **No** new gateway or contract layer beyond existing use-case boundaries (§5.2).

**Existing gap:** Post-login apply today uses the **same** applicant JWT from registration (`applicantHandler.ts` through enrol) — **proposed** splits contexts after login per U-2.

---

## 7. Server-side application progress and resume behaviour

### 7.1 **Existing** persistence

- **Mock:** `backend/applicants.json` — `ApplicantRecord` adds `eligible`, `answers`, `placement`, `enrolment`, optional `user_id` (`shared/services/test/applicantStore.ts`).  
- **Django:** `application_status` on `Applicant` model; no **existing** HTTP API for “next step” or partial progress for UI resume.

### 7.2 Application progress endpoint (resolved — U-6, **proposed — not implemented**)

**Decision:** **Applicants** owns a single **read** endpoint for post-login resume and stepper sync:

| Attribute | Rule |
|-----------|------|
| **Method and path (proposed)** | **`GET /api/v1/applicants/me/progress/`** |
| **Module** | **Applicants** (view/use case under `apps/backend/applicants/`; mock handler equivalent in dual-track) |
| **Authentication** | **Authenticated User session** required (User bearer). **Authentication** establishes identity only — **does not** own application progress. |
| **Authorization / lookup** | **Applicants** resolves the linked **Applicant** from the authenticated **`user_id`**. The client **must not** send **`applicant_id`** to select which record to read. |
| **Behaviour** | Load **persisted** application state; determine the **next incomplete step** server-side. |
| **Response (minimum fields, proposed)** | `application_status`, `completed_steps`, `next_step` — wire names and enums subject to implementation specs / OpenAPI; align `application_status` with `shared/types/applicant/applicant.types.ts` `ApplicationStatus` where applicable. |
| **Client** | **Student Portal** navigates and gates apply routes from **`next_step`**; **must not** independently calculate or override backend progress. |

**Illustrative response (not a final API contract):**

```json
{
  "application_status": "ELIGIBILITY_PASSED",
  "completed_steps": ["registration", "eligibility"],
  "next_step": "needs_assessment"
}
```

The example values are **illustrative** only. Step identifiers, status literals, and HTTP error shapes are **TBD** at implementation time.

### 7.3 Resume and UI behaviour (proposed)

After login, the client **must** use **`GET /api/v1/applicants/me/progress/`** (§7.2) as the source of truth for resume (§6.4).

**Resume rule:** When eligibility and account setup are complete and assessment is not finished → **`next_step`** indicates **Needs Assessment**, not Register.

**UI:** Replace reliance on `ApplyFlowService` alone for resume after login; the service may still **cache** the server response for shell stepper display but **must not** override **`next_step`** from Applicants.

### 7.4 Stepper (proposed)

Update `APPLY_STEPS` order to match §1.1; step indices must align with server `next_step` (implementation detail — not in this ADR).

---

## 8. Django and Mock API migration implications

### 8.1 Django

| Area | **Existing** | **Proposed direction** |
|------|--------------|-------------------------|
| `registration/operations/registration.py` | Creates User + Applicant at register | Register path creates **Applicant only**; move into Applicants use case over time |
| `applicants/models/applicant.py` | `user` FK required | **`user` nullable** until link at password submit (U-4) |
| Eligibility / stages | Not implemented | New Applicants views/use cases |
| Application progress API | Not implemented | **Proposed:** `GET /api/v1/applicants/me/progress/` (§7.2) |
| `user_authentication` | **`PASSWORD_SETUP`** + `CreatePasswordUseCase` requires **existing User** (`auth/create-password/`) | **Retain** for other flows if needed; **apply** journey uses coordinated account+password use case (§4.5) — adapt or add, no second password store |
| `config/urls.py` | Includes `registration.urls` | Keep until alias/redirect period ends |

### 8.2 Mock (`shared/services/test/`)

| Area | **Existing** | **Proposed direction** |
|------|--------------|-------------------------|
| Register | Applicant + applicant JWT | Unchanged principal type until eligibility |
| After eligibility | Status only | **No User**; gate Create Password on eligibility only |
| `account.handlers.ts` | `ENROLLED` gate; applicant JWT + `/applicants/password/` creates **LEARNER** | **Migration:** post-eligibility combined User+password + **APPLICANT** role; Applicants link; idempotent; **not** enrol-gated |
| Create password URL | **Existing** `/api/v1/applicants/password/` (`api_url.ts`) | Implement §4.5 contract (path/body TBD in specs); **do not** assume **`PASSWORD_SETUP`** token shape |
| Progress endpoint | Absent | **Proposed:** `GET /api/v1/applicants/me/progress/` — Applicants handler; User auth; §7.2 (**not implemented**) |
| `applicantHandler.ts` | Stores applicant JWT at register | Pre-login only; login replaces session |

### 8.3 Shared Angular / types

- `shared/services/api_url.ts` — future screen specs should document the **proposed** `GET /api/v1/applicants/me/progress/` constant when implemented.  
- **Do not change** in this ADR phase: handlers, guards, routes (per restrictions).  
- `docs/screens/student/A-01-register.md` remains mock-scoped registration **as shipped** until a requirements revision explicitly alters journey.

---

## 9. Registration module incremental retirement strategy

1. **Document** target Applicants-owned `POST` registration (same wire shape as `RegisterApplicantRequest` where possible).  
2. **Implement** registration use case under `apps/backend/applicants/` (new use case + view) behind feature flag or new route; **keep** `registration/` live.  
3. **Dual-route** period: mock may register on both paths during transition (pattern already exists for `/api/v1/register/applicant/` vs `/api/v1/applicants/` in `applicants.handlers.ts`).  
4. **Redirect** `registration.views.RegistrationView` to Applicants implementation or thin delegate that calls Applicants use case only.  
5. **Remove** direct `UserOperations` calls from registration operations when apply **User creation** moves to **Authentication-coordinated** password submit (§4.5; separate change from register).  
6. **Deprecate** `MODULE_MAPPING["registration"]` activity codes when traffic moves.  
7. **Delete** `apps/backend/registration/` only after explicit product/engineering approval ( **out of scope** for this ADR; module must not be deleted yet).

---

## 10. Risks, dependencies, and unresolved decisions

### 10.1 Risks

| Risk | Notes |
|------|--------|
| Schema FK | **Existing** `Applicant.user` required — migration needed for applicant-without-user phase. |
| Dual-track drift | Mock and Django must implement the same lifecycle gates. |
| A-01 / E2E | Saved tests assume **old** order and mock user-after-enrol; journey change needs new specs/tasks. |
| Account+password orchestration | Partial failure between User create, credential write, and Applicant link (§4.5); compensation/retry must be designed. |
| Mock password URL | **Existing** mock uses `/applicants/password/` after **enrol**; migration to post-eligibility combined flow (§4.5, §8.2). |
| Field names | Mock `disability` vs Django `is_person_with_disability` on registration serializers. |
| Enrol + role atomicity | Partial success if enrolment commits without **`LEARNER`** role update (or vice versa); design transaction/compensation per §4.4. |

### 10.2 Dependencies

- Product sign-off on this ADR.  
- Applicants architecture doc (optional companion to `users-architecture.md`).  
- Screen specs for eligibility exit, create-password placement, sign-in resume, and **`GET /api/v1/applicants/me/progress/`** wire contract (beyond ADR illustrative example).  
- Registry updates (`auth.md`, `data-layer.md`, `data-model.md`) when implementation starts — **not part of this documentation-only change**.

### 10.3 Resolved decisions

| ID | Topic | Decision |
|----|--------|----------|
| **U-1** | **User role lifecycle** | User created at **password submit** (after eligibility pass) with role **`APPLICANT`**; remains **`APPLICANT`** through login, Needs Assessment, and Placement; **`LEARNER`** only after successful **Enrolment Confirmation**. See §4.4. |
| **U-2** | **Authentication contexts** | **Two distinct contexts:** pre-login **Applicant** session (registration through eligibility and Create Password submit); post-login **User** session (after login, role **`APPLICANT`**, Applicant resolved server-side from `user_id`). See §6.3–6.4. |
| **U-3** | **Account + password creation** | **Together** after eligibility pass on password submit; **Authentication** validates password, coordinates **`CreateUserUseCase`**, stores credential; **no** apply-flow reliance on unchanged **`PASSWORD_SETUP`** + existing **`CreatePasswordUseCase`**; **no** second password store; setup token **not assumed** (§4.5). |
| **U-4** | **Applicant–User link** | **Applicants** links after successful coordinated account+password; **`Applicant.user` nullable** before link; idempotent; guards against duplicate User / partial failure (§4.6). |
| **U-5** | **Failed Eligibility and reassessment** | **No User** and **no** password on fail; result persisted; correction/reassess under Applicants; pass → Create Password; Auth/Users inactive until pass + password submit; client must not override server eligibility (§4.7). |
| **U-6** | **Application progress API** | **`GET /api/v1/applicants/me/progress/`** (Applicants); User session; resolve Applicant by `user_id`; response includes `application_status`, `completed_steps`, `next_step`; client navigates per `next_step` — **proposed, not implemented** (§7.2). |

### 10.4 Unresolved decisions (explicit)

| ID | Topic | Notes |
|----|--------|--------|
| — | **Eligibility programme policy** | Attempt **limits**, **cooldowns**, **permitted correction** fields, and **final rejection** rules — programme-specific; **not** specified in this ADR. Implement when product/programme defines them. |

### 10.5 Assumptions (documentation)

- “Option 2” in discovery now means **User at Create Password** (after eligibility pass), not at registration, eligibility-only, or after enrolment.  
- **Authentication** (not Applicants) **coordinates** `CreateUserUseCase` at apply password submit; **Users** remains callable only via application use cases; role promotion still via **`PutUserUseCase`** (or equivalent).  
- Angular continues to use `shared/services/handlers/` as the client boundary.  
- Clean Architecture per app remains mandatory; no new cross-cutting “gateway” layer.  
- Pre-login and post-login are **separate** authentication contexts (U-2).  
- Apply journey uses **one** credential storage path under **Authentication**; exact HTTP route and request body for account+password submit **TBD** in implementation specs.  
- **Existing** `auth/create-password/` + **`PASSWORD_SETUP`** may remain for **non-apply** scenarios that already have a User.  
- **Failed eligibility** never creates a User (U-5); reassessment limits are **programme policy**, not assumed unlimited (§4.7, §10.4).  
- Post-login apply resume uses **`GET /api/v1/applicants/me/progress/`** (U-6, **proposed**); final response schema is **not** fixed by the ADR illustrative example (§7.2).

---

## References (existing artefacts inspected for this ADR)

| Path | Use |
|------|-----|
| `apps/backend/registration/` | Current register + early User creation |
| `apps/backend/applicants/` | Applicant CRUD model |
| `apps/backend/user_authentication/` | **Existing** `CreatePasswordUseCase` (**`PASSWORD_SETUP`**, requires User); target **apply** account+password use case (proposed §4.5) |
| `apps/backend/users/` | User entity and use cases |
| `apps/backend/config/urls.py` | URL mounting |
| `apps/backend/repo_configuration/config.py` | Repository wiring |
| `shared/services/handlers/applicantHandler.ts` | Client register + session |
| `shared/services/test/handlers/applicants.handlers.ts` | Mock register |
| `shared/services/test/handlers/account.handlers.ts` | Mock create password gate |
| `shared/services/api_url.ts` | Endpoint map |
| `apps/student-portal/src/app/app.routes.ts` | Apply route order |
| `apps/student-portal/src/app/features/apply/apply.guards.ts` | Guards |
| `docs/architecture/users-architecture.md` | Cross-module use-case pattern |
| `docs/context-registry/backend.md`, `auth.md`, `data-layer.md` | Registry rules |
| `docs/WALKTHROUGH.md` | Current user-visible journey |

---

*Document path: `docs/architecture/adr-applicant-lifecycle-user-after-eligibility.md`.*