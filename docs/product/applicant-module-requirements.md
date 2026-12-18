# Applicants module — requirements (target)

**Repo:** `LMS-AI-Rules-Experiment` (work branch: `ai-rules-implementation` / `feat/A-01-apply-register` as needed)  
**Scope:** Backend Django app `applicants` only  
**Product flow:** Guest applies with selected course → **PENDING** → admin approve/reject → (auth/users handle account creation)  
**Status:** Target (partially implemented)  
**Last updated:** 2026-12-18  

**Related docs**

- End-to-end journey: personal notes only (e.g. Desktop `learner-application-flow.md` / `.docx`) — **not** tracked in this repo
- Module shape (canonical): [`MODULE_ARCHITECTURE.md`](../../apps/backend/MODULE_ARCHITECTURE.md)
- Reference code: `apps/backend/users/` (entity + use cases + boundaries)
- State-transition pattern: `apps/backend/courses/domain/application/usecases/archive_course.py`

**Out of scope (other modules)**

- Email sending implementation (`notifications`)
- Onboarding token + password HTTP (`user_authentication`)
- `CreateUserUseCase` invocation at password success
- Student/admin portal UI (beyond API contracts below)

---

## 0. Architecture & validation (mandatory)

### 0.1 Clean architecture — framework-independent business logic

- **Domain layer** (`applicants/domain/`): `ApplicantEntity`, use cases, DTO interfaces, boundaries — **pure Python**.
- **No Django / DRF imports** inside `domain/` (no `models`, `rest_framework`, `Request`, ORM).
- **Framework & I/O** outside domain:
  - **Django ORM:** `models/`, `operations/` (single ORM touchpoint, same as `users` / `courses`).
  - **HTTP:** `views/`, `serializers/` — parse request, call use case, map errors to status codes; **no business rules**.
  - **Persistence:** `infrastructure/repository/` (memory + djangodb).
- **Use cases** orchestrate: repository → boundaries → entity rules → persist → boundaries out.
- **Cross-module checks** use **other modules’ use cases** (e.g. `GetUserUseCase`, published course read), not Django models imported in `domain/`.
- **Goal:** Replace DRF/Django later without rewriting approve/reject/register/link rules.

**Layer map**

| Layer | Responsibility | Examples |
|-------|----------------|----------|
| `domain/entities/` | Invariants on one applicant aggregate | province enum, CNIC/mobile shape, `application_status` enum |
| `domain/application/usecases/` | Workflows & rules needing repo or other modules | duplicates, PENDING → approve, published `course_id`, link when APPROVED |
| `domain/.../boundaries/` | DTO ↔ entity mapping + normalization | `RegisterApplicantBoundaries`, `ApplicantBoundaries` |
| `infrastructure/` | Errors, repo impl, applicant JWT helpers | `ApplicantErrorList`, memory/djangodb repo, `applicant_tokens` |
| `views/` + `serializers/` | Auth, HTTP, serialization only | `POST …/approve/` → `ApproveApplicationUseCase` |

**Match `users` / `courses`:** `ApplicantDataInterface`, boundaries, `ApplicantOperations` for ORM, unit tests via `ConfigurationRepository` + memory backend (`REPOSITORY_BACKEND=MEMORY`, `reset_memory_repositories()` in `setUp`).

**Canonical references**

- Shape checklist: `apps/backend/MODULE_ARCHITECTURE.md`
- Validation split (documented on entity): `users/domain/entities/user.py` module docstring
- Cross-module existence: `users/domain/application/usecases/create_user.py` → `GetUserRoleUseCase`
- Dedicated transition use case: `courses/.../archive_course.py` → approve/reject pattern

### 0.2 Validation split (strict)

| Kind | Where | What belongs |
|------|--------|----------------|
| **Base / structural validation** | **`ApplicantEntity` setters only** | Types; required vs empty; format (email, CNIC, mobile); allowed enums (`province`, `gender`, `segment`, `heard_about`, **`application_status`** including `PENDING`, `APPROVED`, `REJECTED`); `user_id` / `id` positive int when set; `course_id` type when on entity; `rejection_reason` type/length caps if modeled |
| **Business validation** | **Use cases only** | Uniqueness (CNIC/email/mobile via repo); **course exists and is published** on register (via `courses` use case — not serializer); **approve/reject only from PENDING**; **link only when APPROVED and `user_id` null**; **CreateApplicant** requires existing user (`GetUserUseCase`); conflicts → `ConflictError` / `ValidationError` + `ApplicantErrorList` (module error strings; exceptions in `common.exceptions`) |

**Do not**

- Put “is course published?” or “can we approve?” in the **entity**.
- Encode review workflow only in generic **PUT** (use dedicated use cases).
- Call ORM or `Course.objects` from **domain**.

**Do**

- Construct entity via **boundaries**, then `create` / `update` so **setters always run**.
- Keep **boundaries** to mapping/normalization (strip, lower, defaults) — no duplicate setter rules (`UserBoundaries` style).
- Map HTTP status codes in **views** only (`MODULE_ARCHITECTURE.md`).

### 0.3 Applicant-specific examples

| Action | Entity (base) | Use case (business) |
|--------|----------------|---------------------|
| **Register** | Valid demographics; `course_id` type; status setter allows `PENDING` | Default **PENDING** (boundary or use case after boundary); check duplicates; verify **published** `course_id`; `create` |
| **Approve** | Status setter allows `APPROVED` | Load; **must be PENDING**; set status; `update`; then caller/view triggers auth onboarding token issue (not ORM in domain) |
| **Reject** | `rejection_reason` rules when set | **PENDING** only; persist reason + `REJECTED` |
| **Link to user** | Valid `user_id` on setter | **APPROVED** + `user_id` was null; optional `GetUserUseCase` |
| **Update (admin)** | Field setters | Full representation PUT per MODULE_ARCHITECTURE; do not bypass approve/reject/link for status |

### 0.4 Tests (architecture)

- **Entity:** `test_applicant_entity.py` — all setter/base cases, new statuses.
- **Use cases:** memory repository only — business matrices; no Django test client required for domain logic.
- **Views:** permissions + wiring; heavy rules stay on use case tests.

### 0.5 Architecture acceptance

- [ ] `domain/` has zero Django/DRF imports.
- [ ] Register / approve / reject / link rules in use cases + entity setters, not serializers.
- [ ] Cross-module calls use **GetXUseCase** pattern (`CreateApplicantUseCase` already uses `GetUserUseCase`).
- [ ] Pattern consistent with `users` / `courses` (boundaries, error list, memory repo tests).

---

## 1. Goals

1. Guest can **submit an application** linked to a **catalog `course_id`** with status **`PENDING`**.
2. Admin can **list** pending applications, **approve** or **reject** with **reason**.
3. After external onboarding creates a user, applicant record can be **linked** via **`user_id`**.
4. No user account creation inside `applicants`; no hard delete of applicants.

---

## 2. Application status lifecycle

| Status | Meaning | Who sets |
|--------|---------|----------|
| **PENDING** | Submitted; awaiting admin | Guest register (default) |
| **APPROVED** | Accepted; learner may complete password onboarding | Admin approve |
| **REJECTED** | Declined | Admin reject |

**Rules**

- Only **PENDING** applications may be approved or rejected.
- **APPROVED** / **REJECTED** are terminal for review (no re-approve without explicit product rule later).
- Reject **must** persist **rejection_reason** (non-empty string — confirm max length in entity setter).
- Legacy wizard statuses (`REGISTERED`, `ELIGIBLE`, `PLACED`, `ENROLLED`, …) may remain in entity until wizard is retired; **new guest register path uses PENDING** (today `RegisterApplicantBoundaries` defaults to `ELIGIBLE` — change required).

---

## 3. Data model

### 3.1 Fields

| Field | Type | Required | Notes |
|-------|------|----------|--------|
| `course_id` | FK → `courses.Course` | Yes on guest register | From catalog Apply |
| `rejection_reason` | Text, nullable | On reject | Not exposed on public guest APIs |
| Demographics | — | As today | name, email, cnic, province, gender, segment, heard_about, … |
| `user_id` | FK User, nullable | Null until linked | Set by **LinkApplicantToUserUseCase** |
| `application_status` | string | Yes | Includes PENDING, APPROVED, REJECTED |

### 3.2 Entity

- Extend `ALLOWED_APPLICATION_STATUSES` with **PENDING**, **APPROVED**, **REJECTED**.
- Setters validate status enum; add setters/getters for `course_id` and `rejection_reason` when modeled on entity.

### 3.3 Migrations

- Django migration(s) for new fields and any DB constraints.

---

## 4. Use cases

### 4.1 New

| Use case | Input | Output | Business rules |
|----------|--------|--------|----------------|
| **ApproveApplicationUseCase** | `applicant_id` | Applicant DTO | Exists; **PENDING** → **APPROVED**; persist via `update`; orchestration hook for **IssueApplicantOnboardingToken** (auth module) |
| **RejectApplicationUseCase** | `applicant_id`, `reason` | Applicant DTO | Exists; **PENDING** → **REJECTED**; save reason; optional notification hook |
| **LinkApplicantToUserUseCase** | `applicant_id`, `user_id` | Applicant DTO | **APPROVED**; `user_id` was null; set link (called from auth onboarding, not from approve) |

Pattern: same as `ArchiveCourseUseCase` — load entity, guard in use case, mutate via entity setters, `repository.update`.

### 4.2 Change existing

| Use case | Requirement |
|----------|-------------|
| **RegisterApplicantUseCase** | Accept **`course_id`**; validate course **published** (courses module); create with **`PENDING`**; duplicate CNIC/email/mobile as today |
| **GetApplicantUseCase** | Admin **filter by status** (at least `pending`) on paginated list |
| **UpdateApplicantUseCase** | Full PUT per MODULE_ARCHITECTURE; align `user_id` rules with guest lifecycle — prefer approve/reject/link for status and linking; fix `user.phone` vs `user.phone_number` when enriching from user |
| **CreateApplicantUseCase** | Unchanged: admin creates applicant for **existing user** — requires `user_id` + `GetUserUseCase` |

### 4.3 Unchanged responsibilities

- Guest register: duplicate CNIC / email / mobile → conflict errors.
- Applicants module **must not** call `CreateUserUseCase`.

---

## 5. HTTP API

| Method | Path | Auth | Body / query | Response |
|--------|------|------|--------------|----------|
| POST | `/api/v1/applicants/` | Guest AllowAny | Register fields + **`course_id`** | Applicant id (+ product decision on interim JWT) |
| POST | `/api/v1/applicants/<id>/approve/` | Superuser | — | Applicant (APPROVED) |
| POST | `/api/v1/applicants/<id>/reject/` | Superuser | `{ "reason": "..." }` | Applicant (REJECTED) |
| GET | `/api/v1/applicants/` | Superuser | `?status=pending` (or equivalent) | Paginated list |
| GET | `/api/v1/applicants/<id>/` | Superuser | — | Detail |
| PUT | `/api/v1/applicants/<id>/` | Superuser | Full representation | As today, aligned with 0.3 |

**Errors (extend `ApplicantErrorList` as needed)**

- Application not pending (approve/reject on wrong status)
- Already approved / already rejected
- Invalid or unpublished `course_id` on register
- Link failed: not approved, or `user_id` already set

---

## 6. Boundaries & DTOs

- **RegisterApplicantBoundaries:** default `application_status=PENDING`; map `course_id`.
- **ApplicantDataInterface / RegisterApplicantDataInterface:** add `course_id`; reject payload for admin.
- **Serializers:** response includes `course_id` and status; hide `rejection_reason` from guest if exposed.

---

## 7. Repository

- Paginated list: filter by `application_status`.
- `create` / `update` persist `course_id`, `rejection_reason`.
- `update(entity)` full entity (MODULE_ARCHITECTURE), not partial field bags in use case.

---

## 8. Integration points

| Direction | Module | Contract |
|-----------|--------|----------|
| Out | **courses** | On register: verify `course_id` is **published** |
| Out | **user_authentication** | After approve: issue onboarding token (use case in auth) |
| Out | **notifications** | Hooks from approve/reject (stub OK in early PR) |
| In | **user_authentication** | After user create: **LinkApplicantToUserUseCase** |
| In | **users** | **GetUserUseCase** for CreateApplicant / link validation |

---

## 9. Tests (`apps/backend/applicants/tests/unit/`)

| File | Covers |
|------|--------|
| `test_register_applicant.py` | **PENDING**, `course_id`, invalid/unpublished course, duplicates |
| `test_approve_application_usecase.py` | Happy path, not found, not pending, double approve |
| `test_reject_application_usecase.py` | Reason required, not pending |
| `test_link_applicant_to_user.py` | Approved + null `user_id`; rejects wrong status |
| `test_get_applicant.py` | By id, not found, pending filter |
| `test_update_applicant.py` | Regressions after `user_id` / full PUT rules |
| `test_applicant_views.py` | Guest POST, admin approve/reject; 403 for non-admin |
| `test_applicant_entity.py` | New statuses and fields |

if any mandatory test case is missing in the existing code, you can add those test cases but inform me before implementing.
Run with `REPOSITORY_BACKEND=MEMORY` and `ConfigurationRepository.reset_memory_repositories()` in `setUp`.


---

## 10. Implementation order (applicants only)

1. Model + entity statuses + `course_id` + `rejection_reason`; migration; register → **PENDING** + `course_id`; tests.
2. **Approve** / **Reject** use cases + routes + tests.
3. **LinkApplicantToUser** + tests; wire from auth in separate PR.
4. **Get** pending filter; **Update** cleanup; view tests.

---

## 11. Open decisions

- Guest **JWT on register** while PENDING: keep, drop, or limited scope?
- **Reject reason** mandatory vs optional?
- **`course_id`** required on every register or optional with validation when present?
- Timeline to retire or map legacy statuses (`ELIGIBLE` wizard)?

---

## 12. Product acceptance checklist

- [ ] Guest register creates **PENDING** applicant with **course_id**
- [ ] Admin can list pending applications
- [ ] Admin approve → **APPROVED** only from **PENDING**
- [ ] Admin reject → **REJECTED** + reason only from **PENDING**
- [ ] Link sets `user_id` on **APPROVED** applicant only
- [ ] Unit tests pass (memory backend)
- [ ] No user row created inside applicants module
- [ ] Architecture acceptance (section 0.5)