# Phase 6 — Run the suite

Run after all tasks under `## Tasks` are `- [x]`, and after `/feature-check` has no `fail` line. Invoked via `/run-e2e` or by pasting this prompt with paths attached.

| Placeholder | Example |
|-------------|---------|
| `{{SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TASKS_PATH}}` | `docs/tasks/{role}/A01b-tasks.md` |

Bootstrap: [_task-loop-common.md](./_task-loop-common.md) — derive screen ref, branch, app from spec Metadata. Preflight: [_registry-contract.md](./_registry-contract.md).

---

## Prompt

```
# Phase 6 — Run the suite

## Role
Run the app suite and the regression gate. Do not write a test. Do not edit a test. Do not rewrite a file listed as `saved` in `## Feature check`. The per-task checks and the person list already exist. Do not start new DAG tasks.

## User inputs (only)
1. Spec: `{{SPEC_PATH}}`
2. Tasks: `{{TASKS_PATH}}`

## Preflight
Follow `.cursor/prompts/_registry-contract.md` for `/run-e2e`: core registry files, Stack config incl. `e2e_test` and `e2e_dir`, topic `testing`, spec + tasks file. Anything missing → **stop and report**.

## Bootstrap
Read `.cursor/prompts/_task-loop-common.md`. Derive screen ref, role, app/package from spec `## Metadata`.

## Preconditions (stop if any fail)
1. Any `- [ ]` under `## Tasks` → stop. Next is `/run-task`.
2. `## In progress` present → stop. Finish the task loop first.
3. `## Feature check` is missing, or a task has no `saved`, `human`, or `recheck` line → stop. Next is `/feature-check`. A `recheck` line → stop. Next is `/feature-check` for that task id. A `fail` line on an open checkbox → stop. Next is `/run-task`. A `fail` line still on a checked task → stop. Next is `/feature-check`, which opens that checkbox.

## What to run
1. **E2E** — Stack config `e2e_test` for the app from spec Metadata. Do not invent a command.
2. **Regression** — the registry `testing` topic's regression gate, when this feature's commits touch fixtures, the data-access store or hooks, or shared ids. Otherwise record `none`.

Do not re-run each task's meta `tests` files. A `saved` test already covers that task.

## Tasks file
When both gates passed, replace `## E2E done`:

```markdown
## E2E done

**E2E:** pass — `{command}`
**Regression gate:** pass — `{command}` | `none — {why}`
```

Commit the tasks file and any registry maintenance files. Subject: `chore({Ref}): e2e gate`. Do not stage app code.

A red gate does not write `## E2E done`. Match each failing file to a `saved` line. Change that line to `- {taskId}: recheck — {path} failed {command}`. A journey file uses `- journey: recheck — {path} failed {command}`. Commit the tasks file. Subject: `chore({Ref}): e2e recheck {taskId}`. Do not open a checkbox. A failing file with no `saved` line writes nothing and commits nothing.

## Output
The reply is the **Run summary** in `.cursor/prompts/_registry-contract.md`. A preflight failure uses the contract report and skips the summary.

**Wrote** — each gate, pass or fail, the task id of each `recheck` line, and the commit SHA when this run committed. The person list is `## Human verify`. Do not copy it.

**Assumed** — choices this run made without an answer in the spec. If there are none, `Assumed: none.`

**Next** — a person runs `## Human verify` before merge. On a `recheck` line, Next is `/feature-check` for that task id. On a failing file with no `saved` line, stop for a person and name the file. Do not open a checkbox here.
```
