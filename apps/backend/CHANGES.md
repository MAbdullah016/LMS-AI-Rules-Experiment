# Changes in this pass

Baseline: the newer snapshot (`fitness-wellness-platform (49)/apps/backend`), which had 15 failing tests.
Result: 304 tests (in-memory backend), 0 failing.

## 1. Error pattern from `users`, applied to every module
`XError.raise_error(CODE, value=)` registry, one class per module, the code kept on the exception (`err.code`)
and Views map **code -> HTTP status**. Applied to: user_role, activity, user_authentication, branches (+ users fixed up).
See `MODULE_ARCHITECTURE.md` -> "Error list" and "Cross-module rules".

## 2. Bugs fixed in the snapshot
| Where | Bug |
|---|---|
| users/views | list/create/detail merged into one class: `GET /users/{id}/` and `PATCH` gone (frontend uses PATCH), every error collapsed to 400 |
| users entity | every password rule raised `PASSWORD_TOO_SHORT` ("at least 8 characters") — now one code per rule |
| users create | password no longer required (validated only if present) — `PASSWORD_REQUIRED` restored |
| users tests | several passed for the wrong reason (duplicate-email test used a password the rules reject) |
| user_authentication view | `user.role.value` on a str (AttributeError on every login); status map keyed by class names that no longer existed (401/403 became 400) |
| branches entity | `set_id` referenced deleted names (NameError) |
| branches | Activity was never recorded; entity validated nothing except name |
| user_role | unhashable role code crashed the lookup; bad code leaked a raw `ValueError` |
| activity | `actor_id` query param compared as a string; tests never reset shared memory repos |

## 3. New modules: `instructors`, `classes`
Endpoints match `shared/services/test/handlers/*.js`:
`/instructors/` `/instructors/{id}/` · `/classes/` `/classes/{id}/` `/classes/{id}/instructor/`
Migrations are HAND-WRITTEN (no Django here): run `makemigrations --check --dry-run` and expect "No changes".

## 4. Instructor is linked to a user (`user_id`)
`Instructor` = instructor-specific profile of a `users.User` (phone, specialization, branch, active flag).
Name/email/role stay on the user and are joined into every response. Rules (create): user exists, has role
INSTRUCTOR, is active, is not already an instructor; branch exists and is active. `user_id` can't change later.
`POST /instructors/` now takes `user_id` (not name/email). `name`/`email` in a body are ignored.
Constructors: Create/Put `(repo, branch_repo, user_repo, activity)`, Delete `(repo, user_repo, activity)`,
Get `(repo, branch_repo, user_repo, provider, today)`; all classes use cases also take `user_repository`.
