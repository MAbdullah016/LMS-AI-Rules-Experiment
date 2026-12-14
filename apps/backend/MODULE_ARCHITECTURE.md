# Module architecture — the one shape every module follows

`users` and `branches` are the two reference implementations. Every
future module (`classes`, `bookings`, `waitlist`, `memberships`,
`instructors`, `attendance`, ...) should be structured **identically** to
these two — same file layout, same class shapes, same conventions. This
doc is the checklist for building one, so the shape doesn't have to be
re-derived (or re-negotiated) each time.

When in doubt, don't guess: open the matching file in `users/` (it's the
more complete reference — it has a role-like enum field, password,
Activity integration) or `branches/` (simpler — no enum, no Activity yet,
good for "what does a plain module look like") and copy its shape.

## File layout

For a new module `widgets`, with a mandatory `name` field and one
enum-like field `status`:

```
widgets/
  apps.py
  urls.py
  permissions.py                              (only if access rules differ from IsSuperUser)
  domain/
    entities/
      widget.py                               WidgetEntity
    application/
      interfaces/
        widget_data.py                        WidgetDataInterface (DTO)
        widget_repository.py                  WidgetRepository (ABC)
      usecases/
        create_widget.py                      CreateWidgetUseCase
        get_widget.py                         GetWidgetUseCase (single + collection)
        put_widget.py                         PutWidgetUseCase
        delete_widget.py                      DeleteWidgetUseCase
        boundaries/
          widget_boundaries.py                WidgetBoundaries
  infrastructure/
    error_list/
      widget.py                               WidgetError + subclasses + MSG_* constants
    repository/
      memory/
        widget.py                             InMemoryWidgetRepository
      djangodb/
        widget.py                             DjangoWidgetRepository + _to_entity()
  operations/
    widget.py                                 WidgetOperations (actual Django ORM calls)
  models/
    widget.py                                 Widget (Django model)
  serializers/
    widget.py                                 WidgetResponseSerializer
  views/
    widget.py                                 WidgetListCreateView, WidgetDetailView
  migrations/
  tests/
    unit/
      test_create_widget.py
      test_get_widget.py
      test_put_widget.py
      test_delete_widget.py
      test_widget_entity.py
```

No `list_widgets.py`, no `WidgetIdBoundaries` — see below.

## Entity (`domain/entities/widget.py`)

Every entity in the codebase already follows this — `UserEntity`
(`users/domain/entities/user.py`, the fullest reference: mandatory
fields, an enum-like field, cross-field business rules elsewhere),
`BranchEntity` (`branches/domain/entities/branch.py`, mandatory `name`
plus several plain pass-through fields), `UserRoleEntity`
(`user_role/domain/entities/user_role.py`, small, has its own
enum-like field), and `ActivityEntity`
(`activity/domain/entities/activity.py`, mostly pass-through, immutable
by convention). Use whichever is closest to the new module's shape as
the literal template rather than writing one from these bullet points
cold.

- Every field — including ones with no validation rule — is exposed as
  an explicit `get_x()`/`set_x()` pair, wired up as
  `x = property(get_x, set_x)` at the end of that field's block. Not the
  `@property`/`@x.setter` decorator shorthand. This is deliberately
  uniform even for fields with no validation (see `BranchEntity.address`
  etc.) — "every field is get/set" is a rule with zero exceptions, so a
  future module never has to decide field-by-field whether a property is
  warranted.
- A mandatory field's `set_x()` raises the module's own
  `InvalidWidgetDataError` (via an `MSG_*` constant from
  `infrastructure/error_list/widget.py`) on `None`/empty/wrong type. An
  optional field's `set_x()` is a plain pass-through, or applies a
  default (e.g. `is_active`: `None` → `True`).
- **If the module has an enum-like field** (`UserEntity.role` is the
  reference): `set_x()` accepts EITHER the raw code string or the enum
  member (an entity reconstructed from a DB row hands it one, a boundary
  crossing from a DTO hands it the other) and validates/normalizes to
  the enum internally. `get_x()` returns the **plain code string**, not
  the enum member — this is what eliminates `entity.x.value` conversions
  scattered across use cases/repositories/operations. Every caller that
  wants the code just reads `entity.x`. See `UserEntity.get_role()`'s
  docstring for the full reasoning (short version: this Enum is a `str`
  mixin, but `str(SomeEnum.MEMBER)` is `"SomeEnum.MEMBER"`, not the code —
  so `.value` is genuinely needed somewhere, and the entity's getter is
  where it belongs, once, rather than at every call site).
- `id` is not mandatory (`None` allowed) if the module uses a
  database-generated integer PK — both repositories assign the real id
  after persistence. See `UserEntity`'s docstring for the full reasoning
  if this ever needs to change (e.g. a UUID PK).
- A field that's transient input, not persisted entity state (like
  `UserEntity`'s password), is NOT a constructor field. Its structural
  rule still lives on the entity as a `@classmethod`, invoked explicitly by
  `CreateWidgetUseCase` at the one point that data actually exists — not
  by the boundary (see Boundaries below).

## Boundaries (`.../usecases/boundaries/widget_boundaries.py`)

- One class, two `@classmethod`s: `input_boundary(data) -> Entity` and
  `output_boundary(entity) -> DataInterface`.
- `input_boundary()` is the ONLY place a `WidgetEntity` is constructed
  from a `WidgetDataInterface`. It does NOT re-run validation the
  entity's setters already do (no duplicate name/email/whatever checks)
  — its job is mapping plus normalization: `.strip()` on free-text
  fields, `.lower()` on things like email, defaulting optional fields
  (`address or ""`, `is_active if ... is not None else True`). Do this
  here, once, not per-use-case — both Create and Put cross this same
  boundary as the first line of `execute()`, so normalizing anywhere
  else means doing it twice (or forgetting to).
- `input_boundary()` does NOT validate anything that isn't a real entity
  field (e.g. password). That's the calling use case's job, done
  explicitly and only where that data actually exists.
- `output_boundary()` just maps entity fields to DTO fields 1:1 — if an
  enum-like field's getter already returns the plain code string (see
  Entity above), there is nothing left to convert here.
- Both `CreateWidgetUseCase` and `PutWidgetUseCase` cross this same
  boundary; `GetWidgetUseCase`/`DeleteWidgetUseCase` do NOT build a
  `WidgetDataInterface` just to push an id through it — see Get/Delete
  below.

## Use cases (`.../usecases/*.py`)

**Create** (`create_widget.py`):
1. Any transient-field validation not on the entity (e.g. password) —
   explicit, first, before the boundary.
2. `id = None` if DB-generated.
3. Cross the boundary: `entity = WidgetBoundaries.input_boundary(data)`.
4. Business rules against `entity.*` (never the original `data` again):
   cross-module existence checks (e.g. does this role/category id still
   exist — delegate to that module's own `GetXUseCase`, don't
   hand-query its repository), uniqueness checks that need the
   repository.
5. `saved = self.repository.create(entity, ...)`.
6. `result = WidgetBoundaries.output_boundary(saved)`.
7. If `self.activity_use_case` is not `None`: `record_created(...)` —
   see Activity below.
8. Return `result`.

**Get** (`get_widget.py`): ONE use case handles both single-id and
collection retrieval — no separate `ListWidgetsUseCase`. `execute(widget_id=None, ...filters)`:
if an id was given, ask the repository for it directly
(`self.repository.get_by_id(widget_id)`) and raise `WidgetNotFoundError`
if `None`; otherwise call `self.repository.list_all(...)`. **No separate
id-shape boundary** (no `WidgetIdBoundaries`) — existence is checked the
moment the repository is asked for that id; a malformed id just won't
match anything and surfaces as `WidgetNotFoundError`, not a distinct
"invalid id" error.

**Put** (`put_widget.py`): full representation, not partial — no
`None`-means-unchanged semantics (an entity's mandatory-field setters
reject `None`, so a genuinely partial DTO can never become a valid
entity on its own). Boundary crosses as line 1 of `execute()`, same as
Create.
1. `entity = WidgetBoundaries.input_boundary(widget_data)`.
2. `existing = self.repository.get_by_id(entity.id)`; raise
   `WidgetNotFoundError` if `None`.
3. Business rules against `entity.*` (existence/uniqueness checks, same
   as Create).
4. **Persist the full entity** — `updated = self.repository.update(entity)`.
   Do NOT compute a field-level diff (`changed = {}`) in the use case
   to decide what to write; that decision belongs to the
   repository/Operations layer (see Repository/Operations below). The
   one exception: a diff that's genuine business logic for the
   operation itself (rare) stays here — what doesn't belong here is
   diff machinery that exists only to feed an Activity log; Activity
   records that an action happened, not what changed (see Activity
   below).
5. `result = WidgetBoundaries.output_boundary(updated)`.
6. Activity, if present: `record_updated(...)`, no `changes=`.
7. Return `result`.

**Delete** (`delete_widget.py`): soft-delete only, never hard-delete
(other modules may reference this row historically).
```python
def execute(self, widget_id) -> "WidgetDataInterface":
    existing = self.repository.get_by_id(widget_id)
    if existing is None:
        raise WidgetNotFoundError(widget_id)
    deleted = self.repository.delete(widget_id)
    result = WidgetBoundaries.output_boundary(deleted)
    if self.activity_use_case is not None:
        self.activity_use_case.record_deactivated(...)
    return result
```
No `WidgetIdBoundaries` here either — same reasoning as Get.

## Repository interface (`.../interfaces/widget_repository.py`)

`ABC` with `create`, `get_by_id`, `list_all`, `update`, `delete`
(+ module-specific methods, e.g. `verify_password` for auth-bearing
modules). **`update(self, widget: WidgetEntity) -> WidgetEntity`** — the
full entity, not `(id, **fields)`. The use case has already crossed the
boundary into a complete, validated entity; persistence gets that
directly. `delete` never returns `None` — it returns the resulting
entity (soft-deleted state), same as everything else.

## Memory repository (`infrastructure/repository/memory/widget.py`)

Dict-backed (`Dict[int, WidgetEntity]`), own `_next_id` counter, no
Django dependency — this is what proves the Clean Architecture split is
real. `update()` mutates the STORED entity's writable fields explicitly
(not a blind `self._store[id] = incoming_entity` replace, and not a
generic `for key, value in fields.items(): setattr(...)` either):
```python
def update(self, widget: WidgetEntity) -> WidgetEntity:
    existing = self._widgets[widget.id]
    existing.name = widget.name
    # ... every field a PUT payload can actually carry ...
    return existing
```
Fields a PUT payload never carries (timestamps like `created_at`, or
anything Django manages via `auto_now`/`auto_now_add`) are deliberately
**not** touched, so they survive an update instead of being silently
wiped by whatever `None` showed up on the incoming entity. If the
module has an `auto_now` field, bump it here explicitly on `update()` to
mirror Django's own behavior (see `InMemoryBranchRepository.update()`'s
`updated_at`); if it has `auto_now_add`, set it once in `create()` (see
`InMemoryUserRepository.create()`'s `created_at`) and never touch it
again.

## Django repository + Operations (`infrastructure/repository/djangodb/widget.py`, `operations/widget.py`)

Two-file split, always:
- **`DjangoWidgetRepository`** implements `WidgetRepository`. Its ONLY
  job is translating between `WidgetModel` and `WidgetEntity`
  (`_to_entity()` at module level) and delegating every actual ORM call
  to `WidgetOperations`. It does not touch `WidgetModel` directly, and
  it does not catch/re-raise `DoesNotExist` on `update()`/`delete()` —
  the calling use case has already confirmed the row exists (step 2 of
  Put/Delete above), so that's dead-code defense, not a real
  requirement. (`get_by_id()` is the one place that legitimately catches
  `DoesNotExist`, since that's the ONE call site allowed to not know
  in advance.)
- **`WidgetOperations`** is the one place in the module that talks to
  the Django ORM. `update_widget(widget: WidgetEntity)` takes the full
  entity (matching the repository interface), fetches the model, sets
  only the writable fields explicitly, `.save()`s, returns the model —
  same shape as `UserOperations.update_user()`. Resolving an
  enum-like field to its FK row (`WidgetStatusModel.objects.get(code=widget.status)`)
  happens here — and needs no `.value`, since the entity's getter
  already returns the plain code (see Entity above).

## Error list (`infrastructure/error_list/widget.py`)

One file per module: a base `WidgetError`, specific subclasses
(`WidgetNotFoundError`, `InvalidWidgetDataError`, plus any
module-specific ones like `EmailAlreadyExistsError` for `users`), and
`MSG_*` string-template constants used both by entity setters and use
cases. Central error-list mechanics beyond this per-module file (a
shared base across all modules) are an explicit boss-reference item —
see the note at the bottom of this doc.

## Activity integration

Optional, uniform, no-op-if-omitted: `__init__(self, repository,
..., activity_use_case=None)`. Never receives/passes an `actor` — the
`activity_use_case` instance passed in (constructed by
`ConfigurationRepository.activity_use_case(request.user)` in the View)
already has one attached. Record the ACTION, never a before/after
diff — `record_created`/`record_updated`/`record_deactivated`, each
called with `module=`, `message=` (plain, e.g.
`f"Updated widget {result.name}"` — no field lists, no `changed.keys()`
joins), `entity_type=`, `entity_id=`. No `changes={...}` kwarg. If a
field-level diff happens to already exist for a real persistence reason
(rare), it's fine to compute — what's not fine is computing one
specifically to feed Activity.

## Tests (`tests/unit/`)

One file per use case, one `test_widget_entity.py` for entity-level
rules directly.

Repository is fetched via `ConfigurationRepository.widget_repository()`
(see "Repository backend selection" below), NOT by instantiating
`InMemoryWidgetRepository()` directly — this is what lets the exact same
test suite run once against Memory and once against Django, by flipping
one `.env` value, with zero test edits (see
`ConfigurationRepository.reset_memory_repositories()`'s docstring for
the full reasoning and `users/tests/unit/test_*.py` /
`branches/tests/unit/test_*.py` for the concrete pattern). Every test
class's `setUp()` calls `ConfigurationRepository.reset_memory_repositories()`
FIRST, before fetching any repository — `ConfigurationRepository` hands
out the SAME shared instance every time, so without the reset, data
created in one test would still be sitting there for the next one.

The one legitimate exception: a test that specifically needs a
GUARANTEED-empty repository (e.g. "collection is empty" — see
`test_filter_with_no_matches_returns_empty` in
`users/tests/unit/test_get_user.py`) constructs
`InMemoryWidgetRepository()` directly for that one case, since
`ConfigurationRepository` can only ever hand back the shared instance,
reset or not, once other fixtures in the same `setUp()` have already
populated it. This is a narrow, named exception — not a reason to fall
back to direct instantiation generally.

Minimum coverage per module (adjust field names, keep the shape):
- **Create**: valid creation, generated id, each mandatory field's
  required/invalid/too-long case, uniqueness conflict if applicable,
  enum-like field's invalid/unrecognized case, default values, Activity
  recorded (if the module has Activity).
- **Get**: existing id, missing id (→ NotFoundError, not a separate
  invalid-id error), collection, empty collection, filters.
- **Put**: valid full update, missing id, non-existent id, each
  mandatory field's validation re-runs, uniqueness conflict, no-op when
  nothing changed, does NOT wipe fields a PUT payload never carries
  (timestamps) — this is the specific regression worth a named test, see
  `test_put_does_not_wipe_created_at` in both `users` and `branches`,
  Activity recorded without a `changes=` diff (if applicable).
- **Delete**: existing, missing, soft-delete only (`is_active=False`,
  row still fetchable), Activity recorded (if applicable).

## Repository backend selection (`.env` → `settings/base.py` → `repo_configuration`)

One env var, `REPOSITORY_BACKEND` (`"DJANGO"` default, or `"MEMORY"`),
read in exactly one place: `config/settings/base.py` sets
`REPOSITORY_BACKEND = os.environ.get("REPOSITORY_BACKEND", "DJANGO").upper()`
(after `load_dotenv(BASE_DIR / ".env")`, so a local `.env` file works
too — see `.env.example`). `repo_configuration/config.py`'s
`ConfigurationRepository` reads `django.conf.settings.REPOSITORY_BACKEND`
— never `os.environ` directly — and every module's Views (AND its
tests — see Tests above) get their repository through
`ConfigurationRepository.widget_repository()`, never by instantiating
`DjangoWidgetRepository()`/`InMemoryWidgetRepository()` themselves. As a
new module's repositories are built, add its factory method(s) to
`ConfigurationRepository` following the exact same
`if _BACKEND == "MEMORY": ... return ... _django` shape the existing
ones use, AND add its Memory repository's `.clear()` call to
`reset_memory_repositories()` — don't invent a different switch
mechanism per module, and don't forget the reset wiring (a module whose
Memory repository isn't cleared there will leak data between tests,
silently, since nothing errors — it'll just look like flaky test
ordering).

Each Memory repository implements a `clear()` method (not part of the
`WidgetRepository` interface — it's test-support only) that resets it
to empty, same shape as `InMemoryUserRepository.clear()`. To actually
verify a module against both backends: set `REPOSITORY_BACKEND=MEMORY`
in `.env`, run the test suite, fix everything; then set
`REPOSITORY_BACKEND=DJANGO` and run the exact same suite again against
a real database — no test should need editing between the two runs.

**Note for whoever runs this next:** wiring every test through
`ConfigurationRepository` means importing `repo_configuration.config`
now pulls in `django.conf.settings` and both Django AND Memory
repository classes at module load — even for a `MEMORY`-backend test
run, the module-level `Django*Repository()` instances still get
constructed (see `repo_configuration/config.py`'s comment on why they're
built eagerly). So Django must be installed and
`DJANGO_SETTINGS_MODULE` configured to run ANY unit test now, including
pure-Memory ones — this is a deliberate trade-off from the boss's
reference (verified test parity between backends) at the cost of the
tests' previous zero-Django-dependency. The `MEMORY`-backend path
(`ConfigurationRepository`, every `reset_memory_repositories()` call,
every rewired test file, run together as one suite so cross-module
singleton sharing was actually exercised, not just each module in
isolation) was verified this way, with only the four `Django*Repository`
classes stubbed out to stand in for a real Django install — those stubs
are not part of this project. The `DJANGO`-backend path itself (real
`DjangoUserRepository`/`UserOperations`/actual ORM calls) was NOT run —
that needs an actual Django install and database, which this couldn't
provide. Run it for real
(`REPOSITORY_BACKEND=MEMORY` first, then `REPOSITORY_BACKEND=DJANGO`)
before trusting the Django side.

## What this doc deliberately does NOT settle yet

One thing the boss has a specific reference pattern for, that shouldn't
be guessed at module-by-module — implement it once, in one place, when
that reference is available, then this doc gets a full section for it,
replacing this one. Until then, each module's `error_list/widget.py`
stays exactly as the "Error list" section above describes — that's a
fine starting shape, just not the final centralized version.

What's been ruled OUT already, from what evidence exists so far (so
don't reintroduce these while exploring this):
- **No new top-level package.** Not `core/`, `common/`, or
  `shared/errors/` — nothing in the boss's reference material shown so
  far calls for one, and the existing `<module>/infrastructure/error_list/<module>.py`
  layout (real code already imports from it, e.g.
  `from users.infrastructure.error_list.user import MSG_EMAIL_REQUIRED, ...`)
  isn't being restructured on a guess.
- **No shared base exception class** (a `DomainError(Exception)` every
  module's `<Module>Error` would inherit from). Each module keeps its
  own `<Module>Error` base for now.
- **HTTP status-code mapping stays where it is** — in each module's
  Views (e.g. `branches/views/branch.py`'s `InvalidBranchDataError:
  status.HTTP_400_BAD_REQUEST` dict) — not folded into whatever the
  centralized error mechanism turns out to be. Domain/application
  errors ("what went wrong") and the HTTP layer ("what status code does
  the client see") are being kept as two separate concerns unless the
  boss's reference explicitly shows them merged.

What's suggested, but NOT yet implemented because the exact API isn't
evidenced: something closer to a registry/lookup (`ErrorList` with
named entries like `email_required`, `invalid_password`, ...) than the
current per-module `MSG_*` string-template constants, with callers
passing an identifier/parameter rather than the raw value — this is
the "ek method banao chaar tareeke se error dene ke bajaye, sirf
parameter bhejni, value nhi" instruction. The missing piece is the
exact call shape (something like `ErrorList.raise_error("EMAIL_REQUIRED")`
was floated as one guess, but that specific API was never shown in the
boss's actual material) — don't build to that guess. When the real
reference shows up, implement it once, across all five existing
modules (`users`, `branches`, `user_role`, `activity`,
`user_authentication`) in a single pass, not module-by-module.
