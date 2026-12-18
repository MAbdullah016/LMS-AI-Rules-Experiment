# Applicant application API

## Metadata

| Field | Value |
|-------|--------|
| Screen id | A-021-applicant-application-api |
| Ref | A-021 |
| Name | Applicant application API |
| App | `apps/backend` **applicants** module |
| Route(s) | N/A (HTTP API only) |
| Roles | Guest (anonymous register), Administrator |
| Type | API / workflow |
| Status | requirements |
| Functional spec | `docs/product/applicant-module-requirements.md` |

## Context

- Guest apply flow follows catalog **Apply** with a **course_id** (consumer **C-012**).
- User accounts, onboarding password, and approval email are **out of scope** for this gate (other modules).
- Domain validation: structural rules on **ApplicantEntity**; business rules in use cases (**MODULE_ARCHITECTURE**).

## Legacy behaviour

| # | Behaviour | Evidence |
|---|-----------|----------|
| 1 | Guest `POST /api/v1/applicants/` without `user_id` runs **RegisterApplicantUseCase** and returns applicant id, **application_status**, and applicant JWT pair. | `apps/backend/applicants/views/applicant.py:98-124` |
| 2 | Guest register boundary sets **application_status** to **ELIGIBLE**, not **PENDING**; no **course_id** on register payload. | `apps/backend/applicants/domain/application/usecases/boundaries/register_applicant_boundaries.py:18-32`; view lacks `course_id` |
| 3 | Superuser `POST` with `user_id` runs **CreateApplicantUseCase** for an existing user. | `applicant.py:71-96` |
| 4 | Superuser `GET` list, by id, by user id, and `PUT` full update exist; no status filter on list. | `applicant.py:44-61`, `127-149`; `get_applicant.py` |
| 5 | No HTTP routes for approve, reject, or link-to-user actions. | `apps/backend/applicants/urls.py` |
| 6 | Register rejects duplicate CNIC, email, or mobile via conflict errors. | `register_applicant.py` |
| 7 | Wizard statuses (**REGISTERED**, **ELIGIBLE**, **PLACED**, etc.) remain on entity enum. | `applicant.py` entity `ALLOWED_APPLICATION_STATUSES` |

Covered: 1 → R-A021-17 (interim JWT); 2 → R-A021-01–R-A021-04; 3 → R-A021-15; 4 → R-A021-10–R-A021-12, R-A021-16; 5 → R-A021-07–R-A021-09; 6 → R-A021-05; 7 → out of scope row 7.

Out of scope: 7 (legacy wizard retirement timeline).

## States

| # | State | Entered when | Leaves to | Who or what triggers it |
|---|--------|----------------|-----------|-------------------------|
| 1 | **Pending** | Guest register succeeds with **PENDING** | **Approved** or **Rejected** | Administrator approve or reject |
| 2 | **Approved** | Administrator approves a **Pending** application | **Linked** (account associated) | **LinkApplicantToUserUseCase** after external user creation |
| 3 | **Rejected** | Administrator rejects a **Pending** application with a reason | None | None |
| 4 | **Linked** | **Approved** applicant receives a **user_id** | None | Onboarding flow in **user_authentication** (out of scope here) |

Legacy entity statuses outside this table may still exist on older rows until the wizard path is retired.

## Summary

This gate extends the Django **applicants** module so guests submit applications with **course_id** and **pending** status against a **published** catalog course, administrators list (with **pending** filter), approve, or reject **pending** rows, and **LinkApplicantToUserUseCase** associates an **approved** applicant with a user after external onboarding — without creating user accounts inside applicants. Existing guest register, admin create, get, and put paths remain; dedicated approve and reject HTTP actions are added. **user_authentication** owns onboarding tokens and password; **notifications** owns email. No browser UI in this gate.

**Order:** Build order **6** in `docs/screens/INDEX.md`; tasks file `docs/tasks/admin/A021-tasks.md` (at `/run-decompose`).

## Layout

No page, panel, or dialog — HTTP responses only (R-A021-01–R-A021-17, R-A021-11–R-A021-12).

## Code shape

Legend: **★** new · **+** changed · **◇** call without change

~~~
┌ package applicants (Django app) ─────────────────────────────────┐
│ ┌ ApplicantEntity + ─────────────────────────────────────────────┐ │
│ │ course_id · rejection_reason ★                                 │ │
│ │ application_status enum + pending/approved/rejected ★            │ │
│ │ setters: structural validation (R-A021-19) ◇ extended           │ │
│ └──────────────┬─────────────────────────────────────────────────┘ │
│ ┌ RegisterApplicantUseCase + ──────┴──────────────────────────────┐ │
│ │ register with course_id · GetCourseUseCase published check ◇   │ │
│ │ duplicate guards ◇ · default pending (R-A021-01–06)            │ │
│ └──────────────┬─────────────────────────────────────────────────┘ │
│ ┌ ApproveApplicationUseCase ★ ───┴──────────────────────────────┐ │
│ │ pending → approved only (R-A021-07, R-A021-09)                   │ │
│ └──────────────┬─────────────────────────────────────────────────┘ │
│ ┌ RejectApplicationUseCase ★ ─────┴──────────────────────────────┐ │
│ │ pending → rejected + reason (R-A021-08–09)                       │ │
│ └──────────────┬─────────────────────────────────────────────────┘ │
│ ┌ LinkApplicantToUserUseCase ★ ────┴──────────────────────────────┐ │
│ │ approved + null user_id → set link (R-A021-14); called from auth │ │
│ └──────────────┬─────────────────────────────────────────────────┘ │
│ ┌ GetApplicantUseCase + ───────────┴──────────────────────────────┐ │
│ │ paginated list status filter pending ★ (R-A021-10)                │ │
│ │ get by id · by user_id ◇ (R-A021-12)                              │ │
│ └──────────────┬─────────────────────────────────────────────────┘ │
│ ┌ CreateApplicantUseCase ◇ · UpdateApplicantUseCase + ───────────┴─┐ │
│ │ admin create/get user ◇ · put must not bypass review use cases   │ │
│ └──────────────┬───────────────────────────────────────────────────┘ │
│ ┌ ApplicantBoundaries + · RegisterApplicantBoundaries + ───────────┴┐│
│ │ map course_id · pending default · reject reason DTO ★              ││
│ └──────────────┬───────────────────────────────────────────────────┘│
│ ┌ ApplicantRepository (memory + djangodb) + ──────────────────────┴┐│
│ │ create/update persist new fields · filter by application_status ★ ││
│ └──────────────┬────────────────────────────────────────────────────┘│
│ ┌ ApplicantView + ─────────────────┴────────────────────────────────┐│
│ │ guest POST register + course_id ★                                  ││
│ │ admin GET/PUT ◇ · ApproveApplicantView ★ · RejectApplicantView ★   ││
│ │ IsSuperUser on admin routes ◇ (R-A021-11)                         ││
│ └──────────────┬─────────────────────────────────────────────────────┘│
│ ┌ issue_applicant_token_pair ◇ — interim JWT on guest register       ││
└────────────────┼────────────────────────────────────────────────────┘
                 │ ◇ GetCourseUseCase.get_published_course_by_id
                 │ ◇ GetUserUseCase (create/link validation)
                 ▼
┌ package courses ◇ ─────────────┐   ┌ package users ◇ ─────────────┐
│ published course read only      │   │ user existence for admin path │
└────────────────────────────────┘   └───────────────────────────────┘

┌ package shared-types + ──────────────────────────────────────────┐
│ ┌ ApplicationStatus + — pending · approved · rejected               │ │
│ ┌ Applicant admin wire + — course_id on ApplicantResponse           │ │
│ ┌ RegisterApplicantRequest + — course_id required on register       │ │
└──────────────────────────────┬─────────────────────────────────────┘
                               ▲
┌ package shared/api + ──────────┴────────────────────────────────────┐
│ RegisterApplicantResponse ◇ · RejectApplicationRequest ★             │
│ ApplicantReject/Conflict error envelopes ◇                           │
└────────────────────────────────────────────────────────────────────┘

Not called from this surface: CreateUserUseCase (R-A021-16); onboarding token issue in user_authentication; notification send; wizard eligibility/placement/enrol endpoints unchanged.
~~~

**What this locks:** **RegisterApplicantUseCase** + **GetCourseUseCase** published check; **ApproveApplicationUseCase**, **RejectApplicationUseCase**, **LinkApplicantToUserUseCase**; admin approve/reject routes; list **pending** filter; entity/model **course_id** and **rejection_reason**; extended **ApplicationStatus** on wire types used by **student-portal** register handler.

**What stays free:** Exact DRF status codes; reject subpath name (`…/reject/` vs action body); whether **LinkApplicantToUserUseCase** gets a dedicated admin HTTP route vs auth-only invocation; max length copy for **rejection_reason**; memory repo `clear()` wiring if already shared.

Verify: `applicants/tests/unit/test_register_applicant.py`, `test_create_applicant.py`, `test_applicant_entity.py` — **none yet** for approve/reject/link/pending filter.

## Requirements

### Guest application submit

A guest can apply to one published catalog course; the system records **Pending** and does not create a user account.

**R-A021-01**. WHEN a guest submits a valid register payload including **course_id**, the applicants module SHALL persist the application with **application_status** **pending** and SHALL associate **course_id**.

**R-A021-02**. WHEN a guest submits register without **course_id**, the applicants module SHALL reject the request and SHALL NOT create an application.

**R-A021-03**. WHEN a guest submits register with **course_id** that does not identify a **published** course, the applicants module SHALL reject the request and SHALL NOT create an application.

**R-A021-04**. WHEN guest register succeeds, the applicants module SHALL NOT create a user account.

**R-A021-05**. WHEN a guest register would duplicate an existing applicant CNIC, email, or mobile, the applicants module SHALL reject the request and SHALL NOT create a second application for that identifier.

Example: second guest with the same CNIC → conflict error; no new row.

**R-A021-06**. Guest register SHALL run through **RegisterApplicantUseCase** and SHALL validate the published course through the **courses** module read API (not direct ORM from applicants domain).

### Administrator review actions

An administrator moves **Pending** applications to **Approved** or **Rejected**; approve does not create a user account.

**R-A021-07**. WHEN an administrator requests approval for an application in **Pending**, the applicants module SHALL set **application_status** to **approved** through **ApproveApplicationUseCase** and SHALL NOT create a user account.

**R-A021-08**. WHEN an administrator requests rejection for an application in **Pending** with a non-empty **reason**, the applicants module SHALL set **application_status** to **rejected**, SHALL persist **rejection_reason**, and SHALL NOT create a user account.

**R-A021-09**. WHEN an administrator requests approval or rejection for an application that is not **Pending**, the applicants module SHALL reject the request and SHALL NOT change **application_status**.

**R-A021-10**. WHEN an administrator requests the applications collection with a **pending** status filter, the applicants module SHALL return only **Pending** applications in paginated results.

Example: `?status=pending` → rows excluded when status is **approved** or **rejected**.

### Administrator read and maintain

Administrators can list, read, and full-update applicant records; linking to a user follows the approved path only.

**R-A021-11**. WHEN a caller without administrator permission attempts applicant list, detail, update, approve, or reject, the applicants module SHALL reject the attempt.

**R-A021-12**. WHEN an administrator requests an applicant by id, the applicants module SHALL return that applicant including **course_id** and **application_status** when stored.

**R-A021-13**. WHEN an administrator updates an applicant through the existing full **PUT** representation, the applicants module SHALL apply changes through **UpdateApplicantUseCase** and SHALL NOT use **PUT** to bypass **ApproveApplicationUseCase**, **RejectApplicationUseCase**, or **LinkApplicantToUserUseCase** for review or link workflow.

**R-A021-14**. WHEN **LinkApplicantToUserUseCase** runs for an **Approved** applicant with no **user_id**, the applicants module SHALL set **user_id** and SHALL reject link when status is not **approved** or **user_id** is already set.

**R-A021-15**. WHEN an administrator creates an applicant for an existing user through **CreateApplicantUseCase**, the applicants module SHALL require a valid **user_id** confirmed via **GetUserUseCase** (unchanged admin path).

### Interim guest session token

Until onboarding tokens exist in **user_authentication**, guest register may still return applicant JWTs.

**R-A021-16**. The applicants module SHALL NOT call **CreateUserUseCase**.

**R-A021-17**. WHEN guest register succeeds, the HTTP response MAY include the existing applicant JWT pair for interim client compatibility until a separate onboarding token replaces it.

### Domain architecture

Business rules stay framework-independent; base field validation stays on the entity.

**R-A021-18**. The applicants **domain** layer SHALL NOT import Django or Django REST framework.

**R-A021-19**. Structural field validation (formats, enums, types) SHALL occur on **ApplicantEntity** setters; uniqueness, course publish checks, and status transition guards SHALL occur in use cases.

## Open Questions

- None.

## Navigation

None in a browser — HTTP only. Guests call **POST** register (consumer **C-012** apply → register with **course_id**). Administrators use operator JWT on list, detail, put, approve, and reject routes. Future **admin-portal** application review UI consumes these APIs in a later gate.

## API contracts

### Types (wire: snake_case)

Extend existing applicant wire types; do not duplicate parallel structs.

```ts
// shared/types/applicant/applicant.types.ts (+)
export type ApplicationStatus =
  | 'pending'
  | 'approved'
  | 'rejected'
  | 'REGISTERED'
  | 'ELIGIBLE'
  // … legacy wizard values retained until retired …
  ;

/** Admin/detail applicant row — aligns with ApplicantResponseSerializer. */
export interface ApplicantDetail {
  id: number;
  user_id: number | null;
  name: string;
  email: string;
  mobile: string;
  cnic: string;
  province: string;
  gender: string;
  is_person_with_disability: boolean;
  segment: string;
  heard_about: string;
  application_status: ApplicationStatus;
  course_id: number; // new (R-A021-12)
  // rejection_reason: admin-only; omit on guest-facing responses when exposed publicly
}

// shared/api/request-models/register-applicant.request.ts (+)
export interface RegisterApplicantRequest {
  name: string;
  cnic: string;
  email: string;
  mobile: string;
  province: string;
  gender: string;
  disability: string;
  segment: string;
  heard_about: string;
  course_id: number; // required (R-A021-02)
}

// shared/api/request-models/reject-application.request.ts (new)
export interface RejectApplicationRequest {
  reason: string;
}

// shared/api/response-models/register-applicant.response.ts (+)
// RegisterApplicantResponse unchanged shape; status may be 'pending'
```

Django **ApplicantResponseSerializer** mirrors **ApplicantDetail**; guest register response keeps **RegisterApplicantResponse** with optional interim tokens (R-A021-17).

### Errors

Conflict on duplicate CNIC/email/mobile (R-A021-05); validation on missing **course_id** or unpublished course (R-A021-02–03); not pending on approve/reject (R-A021-09); administrator permission (R-A021-11). Reuse existing backend **ValidationError** / **ApplicantConflictError** envelopes.

### Provider HTTP

| Method | Path | Request | Response | Error |
|--------|------|---------|----------|-------|
| POST | `/api/v1/applicants/` | `RegisterApplicantRequest` (guest, no `user_id`) | `RegisterApplicantResponse` | validation, conflict, course |
| POST | `/api/v1/applicants/` | admin create body + `user_id` | `ApplicantDetail` | validation (R-A021-15) |
| GET | `/api/v1/applicants/` | query `limit`, `offset`, optional `status=pending` | paginated `ApplicantDetail` | permission |
| GET | `/api/v1/applicants/<id>/` | — | `ApplicantDetail` | not found, permission |
| PUT | `/api/v1/applicants/<id>/` | full applicant body | `ApplicantDetail` | validation, permission |
| POST | `/api/v1/applicants/<id>/approve/` | — | `ApplicantDetail` | not pending, permission |
| POST | `/api/v1/applicants/<id>/reject/` | `RejectApplicationRequest` | `ApplicantDetail` | not pending, permission |

**LinkApplicantToUserUseCase** is invoked from **user_authentication** onboarding (no public route required in this gate unless tasks add an internal/admin hook).

**Checked:** `apps/backend/applicants/views/applicant.py:35-149` — existing register/get/put; `register_applicant_boundaries.py:32` — **ELIGIBLE** default; `urls.py` — no approve/reject; `courses/domain/application/usecases/get_course.py:23` — **get_published_course_by_id**; consumer **C-012** / **shared/services/handlers/applicantHandler** for register wire.

## Split

Status: Not split

## Not split because

Guest register, admin review, and link use case share one **applicants** persistence model and ship as one releasable backend module; splitting would leave approve routes without **pending** register data on the default branch unless feature flags — not warranted for this size.