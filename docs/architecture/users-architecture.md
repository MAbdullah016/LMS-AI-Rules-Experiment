# Users Module — Architecture

This document describes the **Django `users` app** under `apps/backend/users/`: folder layout, responsibilities of each file, internal structure, and end-to-end flows for HTTP APIs, use cases, persistence, and cross-module integration.

The module implements **user identity and profile management** for the LMS backend. It is the project’s custom auth user (`AUTH_USER_MODEL = "users.User"`). Authentication (login, tokens, passwords) lives in the separate `user_authentication` app but **depends on** users use cases, entities, repositories, and error messages.

---

## Table of contents

1. [High-level architecture](#1-high-level-architecture)
2. [Physical folder and file structure](#2-physical-folder-and-file-structure)
3. [Runtime placement in the backend](#3-runtime-placement-in-the-backend)
4. [Layer responsibilities](#4-layer-responsibilities)
5. [HTTP API surface](#5-http-api-surface)
6. [End-to-end request flows](#6-end-to-end-request-flows)
7. [Domain layer — detailed internals](#7-domain-layer--detailed-internals)
8. [Infrastructure layer — detailed internals](#8-infrastructure-layer--detailed-internals)
9. [Django persistence layer — detailed internals](#9-django-persistence-layer--detailed-internals)
10. [Presentation layer — detailed internals](#10-presentation-layer--detailed-internals)
11. [Implicit repository contract](#11-implicit-repository-contract)
12. [Cross-module consumers](#12-cross-module-consumers)
13. [Database schema and migrations](#13-database-schema-and-migrations)
14. [Configuration and dependency injection](#14-configuration-and-dependency-injection)
15. [Testing layout](#15-testing-layout)
16. [Design notes and known gaps](#16-design-notes-and-known-gaps)

---

## 1. High-level architecture

The users module follows **Clean Architecture** layering used across `apps/backend/`:

| Layer | Location (users app) | Depends on |
|------|----------------------|------------|
| **Presentation** | `views/`, `serializers/`, `urls.py` | Use cases, DTOs, shared pagination/permissions |
| **Application** | `domain/application/` | Domain entities, repository abstractions (duck-typed) |
| **Domain** | `domain/entities/` | Common validation only |
| **Infrastructure** | `infrastructure/repository/`, `infrastructure/error_list/` | Domain entities, Django `operations/` + `models/` |
| **Framework / ORM** | `models/`, `manager/`, `operations/`, `migrations/` | Django, `user_role` FK |

```mermaid
flowchart TB
    subgraph Presentation
        URLs[urls.py]
        View[views/user.py UserView]
        Ser[serializers/user.py UserResponseSerializer]
    end

    subgraph Application
        IF[interfaces/user_data.py UserDataInterface]
        UC_CREATE[create_user.py]
        UC_GET[get_user.py]
        UC_PUT[put_user.py]
        UC_DEL[delete_user.py]
        UC_LOGIN[update_last_login.py]
        BND[boundaries/user_boundaries.py]
    end

    subgraph Domain
        ENT[entities/user.py UserEntity]
        ERR[infrastructure/error_list/user_error_list.py]
    end

    subgraph Infrastructure
        DJANGO_REPO[repository/djangodb/user.py]
        MEM_REPO[repository/memory/user.py]
    end

    subgraph ORM
        OPS[operations/user.py]
        MODEL[models/user.py]
        MGR[manager/user_manager.py]
    end

    subgraph External
        CFG[repo_configuration/config.py ConfigurationRepository]
        ROLE[user_role use cases]
        ACT[activity ActivityCoordinator]
        AUTH[user_authentication]
    end

    URLs --> View
    View --> IF
    View --> UC_CREATE & UC_GET & UC_PUT & UC_DEL
    View --> Ser
    View --> CFG
    View --> ACT

    UC_CREATE & UC_PUT --> BND --> ENT
    UC_GET & UC_DEL & UC_LOGIN --> BND
    UC_CREATE & UC_PUT --> ROLE
    ENT --> ERR

    UC_CREATE & UC_GET & UC_PUT & UC_DEL & UC_LOGIN --> DJANGO_REPO & MEM_REPO
    DJANGO_REPO --> OPS --> MODEL
    MODEL --> MGR

  AUTH --> UC_GET & UC_CREATE & UC_LOGIN
  AUTH --> ERR
```

**Data shape through layers:**

- **Inbound (HTTP → domain):** `request.data` → `UserDataInterface` → `UserBoundaries.input_boundary()` → `UserEntity` (validation runs on property setters).
- **Outbound (domain → HTTP):** `UserEntity` → `UserBoundaries.output_boundary()` → `UserDataInterface` → `UserResponseSerializer` → JSON.

Input is **not** validated in DRF request serializers; `UserEntity` is the single validation gate (see `serializers/user.py` module docstring).

---

## 2. Physical folder and file structure

Root path: `apps/backend/users/`

```
users/
├── apps.py                          # Django AppConfig
├── urls.py                          # Route registration for UserView
│
├── views/
│   └── user.py                      # UserView (GET list/detail, POST, PUT, DELETE)
│
├── serializers/
│   └── user.py                      # UserResponseSerializer (output only)
│
├── domain/
│   ├── entities/
│   │   └── user.py                  # UserEntity — validation + in-memory user shape
│   └── application/
│       ├── interfaces/
│       │   └── user_data.py         # UserDataInterface DTO
│       └── usecases/
│           ├── boundaries/
│           │   └── user_boundaries.py
│           ├── create_user.py
│           ├── get_user.py
│           ├── put_user.py
│           ├── delete_user.py
│           └── update_last_login.py
│
├── infrastructure/
│   ├── error_list/
│   │   └── user_error_list.py       # Validation / business error message constants
│   └── repository/
│       ├── djangodb/
│       │   └── user.py              # DjangoUserRepository
│       └── memory/
│           └── user.py              # InMemoryUserRepository (tests / MEMORY backend)
│
├── models/
│   ├── __init__.py                  # Exports User, UserManager
│   └── user.py                      # Django User model (AUTH_USER_MODEL)
│
├── manager/
│   └── user_manager.py              # Custom BaseUserManager (create_user, create_superuser)
│
├── operations/
│   └── user.py                      # UserOperations — thin ORM facade
│
├── migrations/
│   ├── 0001_initial.py
│   ├── 0002_alter_user_managers_alter_user_groups_and_more.py
│   ├── 0003_alter_user_name_and_email_length.py
│   ├── 0004_user_phone_number.py
│   ├── 0005_user_cnic_user_gender.py      # later removed in 0006
│   └── 0006_remove_user_cnic_remove_user_gender.py
│
└── tests/
    └── unit/
        ├── test_user_entity.py
        ├── test_create_user.py
        ├── test_get_user.py
        ├── test_put_user.py
        └── test_delete_user.py
```

**Excluded from runtime architecture (generated/cache):** `__pycache__/`, `*.pyc`.

---

## 3. Runtime placement in the backend

| Concern | Location |
|--------|----------|
| Django app registration | `config/settings/base.py` → `INSTALLED_APPS` includes `"users"` |
| Custom user model | `AUTH_USER_MODEL = "users.User"` in `config/settings/base.py` |
| API mount | `config/urls.py` → `path("api/v1/", include("users.urls"))` |
| Repository selection | `REPOSITORY_BACKEND` env → `settings.REPOSITORY_BACKEND` → `ConfigurationRepository.user_repository()` |
| Activity audit labels | `activity/activity_manager/activity_constants.py` → `MODULE_MAPPING["users"]` |

Effective user API base path:

```text
/api/v1/users/
/api/v1/users/<user_id>/
```

---

## 4. Layer responsibilities

### `apps.py`

- **`UsersConfig`**: Standard Django `AppConfig`; `name = "users"`, `default_auto_field = "BigAutoField"`.

### `urls.py`

- Maps URL patterns to `UserView`.
- Derives route **name prefix** from `MODULE_MAPPING["users"]` via `to_lowercase()` for consistent naming with the activity module.

---

## 5. HTTP API surface

| Method | Path | Handler | Permission | Behavior summary |
|--------|------|---------|------------|------------------|
| `GET` | `/api/v1/users/` | `UserView.get` | `IsSuperUser`, `IsAuthenticated` | Paginated list (`limit`, `offset` query params) |
| `GET` | `/api/v1/users/<user_id>/` | `UserView.get` | same | Single user by ID |
| `POST` | `/api/v1/users/` | `UserView.post` | same | Create user; activity tracked |
| `PUT` | `/api/v1/users/<user_id>/` | `UserView.put` | same | Full update; activity with `old_data` / `new_data` |
| `DELETE` | `/api/v1/users/<user_id>/` | `UserView.delete` | same | Hard delete by ID |
| `DELETE` | `/api/v1/users/` (body) | `UserView.delete` | same | Hard delete by `email` in JSON body |

**Request body fields (POST / PUT):**

| Field | Required on create | Notes |
|-------|-------------------|--------|
| `name` | Yes | Validated in `UserEntity` |
| `email` | Yes | Normalized to lowercase |
| `phone_number` | Yes | Pakistan mobile `+923XXXXXXXXX` after normalization |
| `role_id` | Yes | Must reference existing role (`GetUserRoleUseCase`) |

**Response fields (`UserResponseSerializer`):**

`id`, `name`, `email`, `phone_number`, `role_id`, `is_active`, `last_login`, `created_at`

> `created_at` is present on the serializer but **not** on `UserDataInterface`; it is populated when the serializer receives an object that exposes `created_at` (typically only if the view passes a model-like object). In the current flow, views pass `UserDataInterface` results, so `created_at` may be omitted unless extended — worth verifying at integration time.

---

## 6. End-to-end request flows

### 6.1 List users (paginated `GET /users/`)

```mermaid
sequenceDiagram
    participant Client
    participant UserView
    participant Paginated as paginated_list_response
    participant GetUC as GetUserUseCase
    participant Repo as DjangoUserRepository
    participant Ops as UserOperations
    participant DB as User ORM

    Client->>UserView: GET /api/v1/users/?limit&offset
    UserView->>GetUC: new GetUserUseCase(repo)
    UserView->>Paginated: fetch_page=get_users_page
    Paginated->>GetUC: get_users_page(limit, offset)
    GetUC->>Repo: get_paginated_users(limit, offset)
    Repo->>Ops: list_users_paginated(limit, offset)
    Ops->>DB: select_related(role), order_by, slice
    DB-->>Ops: models, total count
    Ops-->>Repo: list[UserModel], total
    Repo-->>GetUC: PaginatedEntityPage[UserEntity]
    GetUC-->>Paginated: PaginatedResult[UserDataInterface]
    Paginated-->>UserView: Response count/limit/offset/results
    UserView-->>Client: 200 JSON
```

### 6.2 Get user by ID (`GET /users/<id>/`)

1. `UserView.get(request, user_id=…)` instantiates `GetUserUseCase(ConfigurationRepository.user_repository())`.
2. `get_user(user_id)` → repository `get_by_id` → `UserBoundaries.output_boundary`.
3. If missing → `ValidationError` with `UserErrorList.USER_NOT_FOUND`.
4. `UserResponseSerializer(user).data` → `Response`.

### 6.3 Create user (`POST /users/`)

```mermaid
sequenceDiagram
    participant Client
    participant UserView
    participant CreateUC as CreateUserUseCase
    participant Bound as UserBoundaries
    participant Entity as UserEntity
    participant RoleUC as GetUserRoleUseCase
    participant GetUC as GetUserUseCase
    participant Repo
    participant Activity as ActivityCoordinator

    Client->>UserView: POST JSON body
    UserView->>UserView: UserDataInterface from request.data
    UserView->>CreateUC: create_user(user_data)
    CreateUC->>Bound: input_boundary(user_data)
    Bound->>Entity: construct + validate properties
    CreateUC->>RoleUC: get_user_role_by_id(role_id)
    CreateUC->>GetUC: get_user_by_email(email)
    alt email exists
        CreateUC-->>UserView: EMAIL_ALREADY_EXISTS
    end
    CreateUC->>Repo: create(entity)
    Repo-->>CreateUC: UserEntity
    CreateUC->>Bound: output_boundary
    CreateUC-->>UserView: UserDataInterface
    UserView->>Activity: track_activity(request, user_result)
    UserView-->>Client: 201 Created
```

**Password behavior on create:** `UserOperations.create_user` → `UserManager.create_user` with `password=None` → `set_unusable_password()` unless a password is passed at the ORM layer (API does not accept password on user CRUD).

### 6.4 Update user (`PUT /users/<id>/`)

1. Build `UserDataInterface` with `id=user_id` from URL plus body fields.
2. `PutUserUseCase.put_user`:
   - `input_boundary` → validated `UserEntity`.
   - Load existing via `GetUserUseCase.get_user(entity.id)`.
   - Email uniqueness: if another user has same email → `EMAIL_ALREADY_EXISTS`.
   - `GetUserRoleUseCase.get_user_role_by_id(entity.role_id)`.
   - `repository.update(entity)`.
3. Returns `(result, existing)` for activity diffing.
4. `ActivityCoordinator().track_activity(..., old_data=existing, new_data=result)`.

### 6.5 Delete user (`DELETE`)

**By ID:** `DeleteUserUseCase.delete_user_by_id` → load user → `repository.delete(id)` (hard delete in ORM).

**By email:** `delete_user_by_email` when `user_id` is absent and `request.data["email"]` is set.

Also exposes **`deactivate_user_by_id`** / **`deactivate_user_by_email`** on the use case (sets `is_active=False`), but **`UserView.delete` does not call deactivate** — only hard delete paths.

Activity is tracked on successful delete.

### 6.6 Update last login (no HTTP route in `users`)

Used internally from `user_authentication`:

1. `AuthenticateUserUseCase` authenticates credentials.
2. `UpdateLastLoginUseCase.update_last_login(user.id)` → `user_repository.touch_last_login(user_id)`.

On Django, last login is often updated via `user_authentication.operations.UserAuthenticationOperations.touch_last_login` rather than `DjangoUserRepository` (see [§16](#16-design-notes-and-known-gaps)).

---

## 7. Domain layer — detailed internals

### 7.1 `domain/application/interfaces/user_data.py`

**`UserDataInterface`** — `@dataclass` transport object between views and use cases.

| Attribute | Type | Role |
|-----------|------|------|
| `id` | `Optional[int]` | Set on update; `None` on create |
| `name`, `email`, `phone_number` | `Optional[str]` | Profile fields |
| `role_id` | `Optional[int]` | FK to `user_role.UserRole` |
| `is_active` | `Optional[bool]` | Defaults handled in boundaries |
| `last_login` | `Optional[datetime]` | Read-mostly from persistence |

No validation logic here — intentionally dumb DTO.

---

### 7.2 `domain/application/usecases/boundaries/user_boundaries.py`

**`UserBoundaries`** — maps DTO ↔ entity.

| Method | Input | Output | Behavior |
|--------|-------|--------|----------|
| `input_boundary` | `UserDataInterface` | `UserEntity` | Strips name/email/phone; lowercases email; `is_active` default `True` if `None` |
| `output_boundary` | `UserEntity` | `UserDataInterface` | Field-wise copy |
| `input_list_boundary` | `list[UserDataInterface]` | `list[UserEntity]` | List map |
| `output_list_boundary` | `list[UserEntity]` | `list[UserDataInterface]` | List map |

Constructing `UserEntity` triggers **all property validators**.

---

### 7.3 `domain/entities/user.py` — `UserEntity`

**Purpose:** Framework-agnostic user with **property-based validation** via `common.exceptions.validation_error.ValidationError` and `UserErrorList` messages.

**Constants:**

- `MAX_NAME_LENGTH = 50`
- `MAX_EMAIL_LENGTH = 40`
- `MAX_PHONE_LENGTH = 16`

**Properties (each with getter/setter):**

| Property | Validation highlights |
|----------|----------------------|
| `id` | Optional; if set: must be `int`, not `bool`, `> 0` |
| `name` | Non-empty string after strip; max length |
| `email` | Lowercase; length; single `@`; local-part and domain rules (RFC-inspired); TLD alpha, min length 2 |
| `phone_number` | Required string; normalizes Pakistani formats (`03…`, `92…`, `3…`) to `+923XXXXXXXXX`; regex `\+923\d{9}` |
| `role_id` | Required int, `> 0`, not bool |
| `is_active` | Must be `bool` |
| `last_login` | `None` or `datetime` |

**Flow:** Any use case that calls `UserBoundaries.input_boundary` or constructs `UserEntity` directly will enforce these rules before persistence.

---

### 7.4 Use cases — file-by-file flow

#### `create_user.py` — `CreateUserUseCase`

| Step | Action |
|------|--------|
| Constructor | Stores `user_repository`, `user_role_repository` |
| `create_user(user_data)` | 1. `input_boundary` → entity |
| | 2. Verify role exists (`GetUserRoleUseCase.get_user_role_by_id`) |
| | 3. `GetUserUseCase.get_user_by_email` — if found → `EMAIL_ALREADY_EXISTS` |
| | 4. `user_repository.create(entity)` |
| | 5. `output_boundary` → return DTO |

#### `get_user.py` — `GetUserUseCase`

| Method | Flow |
|--------|------|
| `get_user(user_id)` | `get_by_id` → if `None` → `USER_NOT_FOUND` → else `output_boundary` |
| `get_user_by_email(email)` | `get_by_email` → `None` or DTO (no error if missing) |
| `get_user_by_role_id(role_id)` | `list_all(role_id)` → `output_list_boundary` |
| `get_all_users()` | `list_all()` → list DTO |
| `get_users_page(limit, offset)` | `PaginatedQuery.paginated_query` with `get_paginated_users` + `output_list_boundary` |

#### `put_user.py` — `PutUserUseCase`

| Step | Action |
|------|--------|
| `put_user(user_data)` | 1. `input_boundary` |
| | 2. `get_user(entity.id)` — must exist |
| | 3. Email conflict check vs other users |
| | 4. Role exists check |
| | 5. `repository.update(entity)` |
| | 6. Return `(new_dto, previous_dto)` |

#### `delete_user.py` — `DeleteUserUseCase`

| Method | Persistence | Preconditions |
|--------|-------------|---------------|
| `delete_user_by_id` | `repository.delete` | User must exist |
| `delete_user_by_email` | `repository.delete` | User must exist |
| `deactivate_user_by_id` | `repository.deactivate` | Must be active else `USER_ALREADY_INACTIVE` |
| `deactivate_user_by_email` | `repository.deactivate` | Same |

Note: `deactivate_user_by_email` does not handle `existing is None` before reading `existing.is_active` — callers must ensure email resolves (view does not expose deactivate today).

#### `update_last_login.py` — `UpdateLastLoginUseCase`

| Step | Action |
|------|--------|
| `update_last_login(user_id)` | `touch_last_login(user_id)` on repository |
| | If falsy return → `USER_NOT_FOUND` |
| | Else `output_boundary(updated_user)` |

---

### 7.5 `infrastructure/error_list/user_error_list.py`

Central string constants for validation and business errors. **Users-specific** entries include profile, role, and user-not-found messages. The class also carries **shared** strings used by `user_authentication` and `user_role` (password, token, role delete guards, etc.) for a single catalog.

Primary users CRUD / profile codes:

- Identity: `USER_NOT_FOUND`, `USER_ID_INVALID`, `USER_ID_INVALID_TYPE`, `USER_ALREADY_INACTIVE`
- Email: `EMAIL_REQUIRED`, `EMAIL_TOO_LONG`, `EMAIL_ALREADY_EXISTS`, `INVALID_EMAIL_FORMAT`
- Name / phone: `NAME_*`, `PHONE_NUMBER_*`, `INVALID_PHONE_NUMBER`
- Role: `ROLE_REQUIRED`, `ROLE_UNRECOGNIZED`, `ROLE_HAS_USERS`
- State: `IS_ACTIVE_INVALID`, `LAST_LOGIN_INVALID`

---

## 8. Infrastructure layer — detailed internals

### 8.1 `infrastructure/repository/djangodb/user.py` — `DjangoUserRepository`

**Private mapper:** `_to_entity(model: UserModel) -> UserEntity` copies ORM fields into entity (no `created_at` on entity).

| Repository method | Delegates to | Notes |
|-------------------|--------------|-------|
| `create` | `UserOperations.create_user` | |
| `get_by_id` | `get_user_by_id` | Catches `DoesNotExist` → `None` |
| `get_by_email` | `get_user_by_email` | Email stripped/lowercased in operations |
| `list_all(role_id?)` | `list_users` | `select_related("role")` |
| `get_paginated_users` | `list_users_paginated` via `PaginatedRepository.execute` | Order: `-created_at`, `id` |
| `update` | `update_user` | |
| `delete` | `delete_user` | Hard `model.delete()` |
| `deactivate` | `deactivate_user` | `is_active=False` |
| `exists_by_role_id` | `exists_by_role_id` | Used indirectly when deleting roles |

**Does not implement:** `touch_last_login` (see gaps).

---

### 8.2 `infrastructure/repository/memory/user.py` — `InMemoryUserRepository`

**State:**

- `_users: Dict[int, UserEntity]`
- `_created_at: Dict[int, datetime]` — for pagination ordering
- `_passwords: Dict[int, str]` — used by auth memory repo (`verify_password`, `set_password`)
- `_next_id: int` — auto-increment IDs

| Method | Behavior |
|--------|----------|
| `create` | Assign id, store entity + timestamp |
| `get_by_id` / `get_by_email` | Dict / scan |
| `list_all` | Optional filter by `role_id` |
| `get_paginated_users` | Sort by `-created_at`, `id`; slice page |
| `update` | Mutate stored entity fields |
| `delete` | Pop user and related maps |
| `deactivate` | **Currently aliases `delete`** (removes record) — differs from Django `deactivate_user` |
| `touch_last_login` | Sets `last_login` on entity; **returns `None`** |
| `clear` | Reset all state — called from `ConfigurationRepository.reset_memory_repositories()` |

**Legacy drift:** `update()` still references `cnic` and `gender` on `UserEntity`, removed from the domain model and DB in migration `0006`. Memory-only tests that hit `update` without those attributes should be kept in sync.

---

## 9. Django persistence layer — detailed internals

### 9.1 `models/user.py` — `User`

Inherits `AbstractBaseUser` + `PermissionsMixin`.

| Field | Type | Notes |
|-------|------|-------|
| `name` | `CharField(50)` | |
| `email` | `EmailField(40, unique=True)` | `USERNAME_FIELD` |
| `phone_number` | `CharField(16)` | |
| `role` | FK → `user_role.UserRole`, `PROTECT`, `related_name="users"` | |
| `is_active` | `bool`, default `True` | |
| `is_staff` | `bool`, default `False` | |
| `created_at` / `updated_at` | auto timestamps | |
| (from `AbstractBaseUser`) | `password`, `last_login` | |

**Meta:** `db_table = "users"`, `ordering = ["-created_at"]`.

**`objects`:** `UserManager()` instance.

---

### 9.2 `manager/user_manager.py` — `UserManager`

Extends `BaseUserManager`.

| Method | Flow |
|--------|------|
| `get_queryset` | `select_related("role")` on all queries |
| `_resolve_role_id(role_id)` | `None` → intended default learner role; `int` → `UserRoleModel.objects.get(pk=…)`; `UserRoleModel` instance → return; else treat as **role code** string lookup |
| `create_user(...)` | `normalize_email`, build model with resolved role, password or unusable password, `save` |
| `create_superuser(...)` | Defaults `role_id="ADMIN"`, `is_staff`, `is_superuser`, delegates to `create_user` |

Module constant `DEFAULT_LEARNER_ROLE_ID = 3` is referenced as `self.DEFAULT_LEARNER_ROLE_ID` in `_resolve_role_id` — ensure this is defined on the manager class in runtime (or use the module constant) to avoid `AttributeError` when `role_id` is omitted.

---

### 9.3 `operations/user.py` — `UserOperations`

Static ORM façade — **no business rules** (entity validation happens before calls).

| Static method | ORM behavior |
|---------------|--------------|
| `create_user(entity)` | `UserModel.objects.create_user(...)` |
| `get_user_by_id` | `get(pk=…)` — may raise `DoesNotExist` |
| `get_user_by_email` | `get(email=normalized)` |
| `list_users(role_id?)` | `select_related("role").all()` + optional filter |
| `list_users_paginated(limit, offset, role_id?)` | count + slice ordered queryset |
| `exists_by_role_id(role_id)` | `.exists()` |
| `update_user(entity)` | load model, assign fields, `save(update_fields=[...])` |
| `deactivate_user(user_id)` | `is_active=False` |
| `delete_user(user_id)` | hard delete; **re-attaches `pk` on detached instance** so callers can still read id after delete |

---

## 10. Presentation layer — detailed internals

### 10.1 `views/user.py` — `UserView`

**Class:** `APIView` with `permission_classes = [IsSuperUser, IsAuthenticated]`.

| HTTP | Method | Repository / use cases |
|------|--------|------------------------|
| GET | `get` | `GetUserUseCase`; pagination helper for list |
| POST | `post` | `CreateUserUseCase` + `role_repository` |
| PUT | `put` | `PutUserUseCase` + activity diff |
| DELETE | `delete` | `DeleteUserUseCase` by id or email |

**Dependencies:**

- `ConfigurationRepository.user_repository()` / `role_repository()`
- `paginated_list_response` for list GET
- `ActivityCoordinator().track_activity` on mutating operations

---

### 10.2 `serializers/user.py` — `UserResponseSerializer`

DRF `Serializer` with **read-only field declarations** matching `UserDataInterface` plus `created_at`. Used exclusively for **responses**; no `create`/`update` hooks.

---

### 10.3 `urls.py`

Two `path()` entries pointing at the same `UserView` class — list vs detail distinguished by presence of `user_id` kwarg in the view methods.

---

## 11. Implicit repository contract

There is no formal Python `Protocol` file; use cases expect a repository implementing:

| Method | Signature (conceptual) | Return |
|--------|------------------------|--------|
| `create` | `(user: UserEntity)` | `UserEntity` |
| `get_by_id` | `(user_id: int)` | `Optional[UserEntity]` |
| `get_by_email` | `(email: str)` | `Optional[UserEntity]` |
| `list_all` | `(role_id: Optional[int] = None)` | `List[UserEntity]` |
| `get_paginated_users` | `(limit: int, offset: int)` | `PaginatedEntityPage[UserEntity]` |
| `update` | `(user: UserEntity)` | `UserEntity` |
| `delete` | `(user_id: int)` | `UserEntity` |
| `deactivate` | `(user_id: int)` | `UserEntity` |
| `exists_by_role_id` | `(role_id: int)` | `bool` |
| `touch_last_login` | `(user_id: int)` | `Optional[UserEntity]` — **expected by `UpdateLastLoginUseCase`; not on `DjangoUserRepository`** |

`InMemoryUserRepository` additionally implements password helpers for authentication tests.

---

## 12. Cross-module consumers

| Consumer module | What it imports from `users` |
|-----------------|------------------------------|
| **`user_authentication`** | `GetUserUseCase`, `CreateUserUseCase`, `UpdateLastLoginUseCase`, `UserBoundaries`, `UserDataInterface`, `UserEntity`, `UserErrorList` |
| **`user_role`** | `GetUserUseCase`, `UserErrorList` (`DeleteUserRoleUseCase` blocks delete if users assigned) |
| **`activity`** | Creates users in tests via `CreateUserUseCase`; FK `actor` → `users.User` |
| **`applicants`** | Migration FK to `AUTH_USER_MODEL` |
| **`repo_configuration`** | Wires `DjangoUserRepository` / `InMemoryUserRepository` singletons |

```mermaid
flowchart LR
    users[users app]
    auth[user_authentication]
    role[user_role]
    activity[activity]
    applicants[applicants]

    auth -->|read/update users, last login| users
    role -->|list users by role before role delete| users
    activity -->|audit actor FK| users
    applicants -->|profile link| users
```

---

## 13. Database schema and migrations

**Current model fields** (after `0006`): no `cnic` / `gender`; includes `phone_number`.

Migration timeline (simplified):

1. **0001** — Initial `users` table, role FK, auth M2M groups/permissions.
2. **0002** — Custom manager alignment.
3. **0003** — Shorter `name` / `email` max lengths (50 / 40).
4. **0004** — `phone_number` added.
5. **0005** — Experimental `cnic`, `gender` (removed next).
6. **0006** — Remove `cnic`, `gender` to match `UserEntity` / product direction.

**Referential integrity:** `role` uses `on_delete=PROTECT` — roles cannot be deleted while referenced; application layer also checks `ROLE_HAS_USERS`.

---

## 14. Configuration and dependency injection

`repo_configuration/config.py`:

```text
REPOSITORY_BACKEND == "MEMORY"  → InMemoryUserRepository (unit tests)
else                            → DjangoUserRepository (production / dev DB)
```

Views **never** instantiate repositories directly; they always use `ConfigurationRepository.user_repository()` and `role_repository()`.

Tests call `ConfigurationRepository.reset_memory_repositories()` in `setUp` when running against MEMORY backend.

---

## 15. Testing layout

| File | Focus |
|------|--------|
| `test_user_entity.py` | Property validation matrix on `UserEntity` |
| `test_create_user.py` | Create use case + email uniqueness + role checks |
| `test_get_user.py` | Get by id/email, pagination, not found |
| `test_put_user.py` | Update + email conflict |
| `test_delete_user.py` | Delete and deactivate paths, error cases |

Run (from `apps/backend`):

```bash
python -m unittest discover -s users/tests -v
```

Tests exercise **use cases + in-memory repository** without Django HTTP stack.

---

## 16. Design notes and known gaps

1. **Delete semantics:** `DeleteUserUseCase` wired from `UserView` performs a **hard delete** (`UserOperations.delete_user`). Separate **deactivate** methods exist but are not exposed on `UserView`. Product docs elsewhere may describe soft-delete — align API with intended behavior.

2. **`UpdateLastLoginUseCase` vs repositories:** Use case calls `user_repository.touch_last_login`. `DjangoUserRepository` does not define this method; Django auth flow updates last login via `user_authentication.operations.UserAuthenticationOperations.touch_last_login`. Consider adding `touch_last_login` to `DjangoUserRepository` (delegating to the same ORM update) for a consistent contract.

3. **In-memory `touch_last_login`:** Returns `None`, while `UpdateLastLoginUseCase` expects a `UserEntity` — memory-backed auth tests may rely on side effects on the stored entity rather than the use case return value; worth aligning return type with Django path.

4. **In-memory `deactivate`:** Implements removal, not `is_active=False` — behavioral mismatch with Django repository.

5. **In-memory `update`:** References removed `cnic` / `gender` attributes — stale relative to `UserEntity`.

6. **`UserManager` default role:** `_resolve_role_id` uses `self.DEFAULT_LEARNER_ROLE_ID`; confirm class-level binding vs module constant `DEFAULT_LEARNER_ROLE_ID = 3`.

7. **Response `created_at`:** Serializer includes `created_at`; `UserDataInterface` / `output_boundary` do not — list/detail responses may omit it unless mapping is extended.

8. **Validation split:** By design, DRF does not validate POST/PUT bodies; invalid payloads surface as domain `ValidationError` from `UserEntity`, not serializer field errors.

---

## Quick reference — file → responsibility

| File | One-line responsibility |
|------|-------------------------|
| `urls.py` | Register list/detail routes |
| `views/user.py` | HTTP adapter, permissions, activity hooks |
| `serializers/user.py` | JSON output shape |
| `domain/entities/user.py` | Business validation rules |
| `domain/application/interfaces/user_data.py` | Use case DTO |
| `domain/application/usecases/boundaries/user_boundaries.py` | DTO ↔ entity mapping |
| `domain/application/usecases/*.py` | Application workflows |
| `infrastructure/error_list/user_error_list.py` | Error message catalog |
| `infrastructure/repository/djangodb/user.py` | DB-backed repository |
| `infrastructure/repository/memory/user.py` | Test / MEMORY repository |
| `models/user.py` | Django ORM model |
| `manager/user_manager.py` | User creation / queryset defaults |
| `operations/user.py` | ORM query/command helpers |
| `apps.py` | Django app config |
| `migrations/*` | Schema history |
| `tests/unit/*` | Use case and entity tests |

---

*Document path: `docs/architecture/users-architecture.md` — generated from the codebase under `apps/backend/users/`.*