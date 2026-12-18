# Phase 6 — Run the suite and verify the ticket

Run after all tasks under `## Tasks` are `- [x]`, and after `/feature-check` has no `fail` line. Invoked via `/run-e2e` or by pasting this prompt with paths attached. This is the ticket check as well as the suite run. It does not add a command.

| Placeholder | Example |
|-------------|---------|
| `{{SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TASKS_PATH}}` | `docs/tasks/{role}/A01b-tasks.md` |

Bootstrap: [_task-loop-common.md](./_task-loop-common.md) — derive screen ref, branch, app from spec Metadata. Section shapes for `## Verification`, `## Registry updates`, pivot/rebase: that file. Preflight: [_registry-contract.md](./_registry-contract.md).

---

## Prompt

```
# Phase 6 — Run the suite and verify the ticket

## Role
Run the app suite and the regression gate. Trace every requirement to code and to a test or a mapped deferral. Propose durable registry updates; write only what the person in this session accepts. Do not write a test. Do not edit a test. Do not delete a test. Do not rewrite a file listed as `saved` in `## Feature check`. Do not start new DAG tasks.

## User inputs (only)
1. Spec: `{{SPEC_PATH}}`
2. Tasks: `{{TASKS_PATH}}`

## Preflight
Follow `.cursor/prompts/_registry-contract.md` for `/run-e2e`: core registry files, Stack config incl. `e2e_test` and `e2e_dir`, topic `testing`, spec + tasks file. Anything missing → **stop and report**. Next for E2E gaps: `/wire-e2e-preflight` in the product repo (not this prompt).

## Bootstrap
Read `.cursor/prompts/_task-loop-common.md`. Derive screen ref, role, app/package from spec `## Metadata`.

## Preconditions (stop if any fail)
1. Any `- [ ]` under `## Tasks` → stop. Next is `/run-task`.
2. `## In progress` present → stop. Finish the task loop first.
3. `## Feature check` is missing, or a task has no `saved`, `human`, or `recheck` line → stop. Next is `/feature-check`. A `recheck` line → stop. Next is `/feature-check` for that task id. A `fail` line on an open checkbox → stop. Next is `/run-task`. A `fail` line still on a checked task → stop. Next is `/feature-check`, which opens that checkbox.

## Rebase
Last feature-check commit = `git log --format='%H %s' **Branch:**` first subject containing `feature check`. If none, write `rebase check not run — no feature-check commit` as a **Notes:** line in `## Verification` and continue.

If `git reflog` shows a `rebase` entry whose time is newer than that commit, those checks are void ([_task-loop-common.md](./_task-loop-common.md) **Pivot and rebase**). Grep the tree for every name this feature removed or renamed. Fix each hit in product code. Do not edit or delete a test; a test-file hit is the unowned-file Next below. Re-run the affected tasks' gates (`unit_test` on their meta `tests`, then `typecheck`). Do not stop for `/feature-check` here; do not treat a missing reflog (fresh clone) as a rebase. Then continue.

## Test subset (not the full suite)
Derive the list from the feature diff. Do not pick it by judgment.

```bash
git diff --name-only $(git merge-base <default-base> HEAD)...HEAD
```

`<default-base>` is `origin/HEAD`'s branch, else `main` / `master` (same as [change-range.md](../skills/review-order/change-range.md)). Map each changed file: the saved `## Feature check` file for the **task that lists that path**; a colocated test the `testing` topic names; every meta `tests` file on a task that lists the path; **and the changed file itself** when it is already a test or a saved exam path. Take the union. Run each with Stack config `unit_test` or `scenario_test` as that file's kind. Do not invent a command.

If the feature diff includes a non-markdown product file (not a test, not a saved exam) and the union is empty, that is a verification failure, not a silent pass. Markdown/tasks/registry-only diffs may have an empty union; say so.

**A subset not reported as a subset is the failure mode.** Do not write "the tests pass" when what passed was this list. In `## Verification`, name every file that ran and **what was not run** (remaining tests in the app, the rest of `e2e_test` if this run's `e2e_test` is scoped). Include the Stack config keys for the full run, ready for a person to paste.

## Reconcile E2E deferrals
Read `## E2E deferrals`, ticked tasks, `## Scenarios`, `## Feature check`, and `## Human verify`. Add a bullet for any completed task that created a flow only a browser can observe, if it is missing. Mark a bullet whose task no longer exists. Map **every** bullet to a saved test (file + title), a journey script, or an existing `## Human verify` line for that task. A task whose `## Feature check` line is `human` maps its deferral to that line (or to Pending if Human verify has no row yet) — **not** FAIL. Write that table into `## Verification` only. Do not add lines to `## Human verify`. A bullet that maps to none of those, and whose task is not `human`, is a verification failure. A bullet that goes away says why on its line. Each `human` `## Scenarios` row joins this table as Pending.

## What to run (suite)
1. **E2E** — Stack config `e2e_test` for the app from spec Metadata. Do not invent a command.
2. **Regression** — the registry `testing` topic's regression gate, when this feature's commits touch fixtures, the data-access store or hooks, or shared ids. Otherwise record `none`.

Do not re-run each task's meta `tests` files except as the subset above. A `saved` test already covers that task.

## Ticket check (write `## Verification`)
Replace `## Verification`. Status first (`PASS` | `FAIL`, Blocking, Pending) per [_task-loop-common.md](./_task-loop-common.md). Then:

- Suite results, verbatim on failure.
- **E2E deferrals** — the table above, each row passed / failed / manual pending.
- **Acceptance coverage** — for each task, each Try/See (Acceptance) bullet and the test that asserts it. A bullet with no test is a verification failure, except when that task's `## Feature check` line is `human` — then the bullet is **Pending** (Human verify), not FAIL. List missing `Red run:` lines only for `tdd` behavioural tasks (not `ui`, not `Red run: skipped`). Those lines are notes, not failures.
- **Requirements traceability** — for each EARS ID, cite the code that satisfies it **and** what checks it: a test (file and title), a `## Scenarios` row, an E2E deferral, or a numbered Human verify step. Code with none of these is a verification failure.
- **Legacy parity** — each `## Legacy behaviour` row is covered by a requirement traced above or listed `Out of scope`. A row that is neither is a verification failure. No table: write `None — new behaviour`.
- **Contract drift** — `## Code shape` and API `Checked:` lines still match what was built. Drift is fine; leaving it unreconciled is not — update those spec sections or record why they changed.
- The test subset and **what did not run**.

FAIL means at least one verification failure in those sections. Pending Human verify rows do not make it FAIL. Nothing here gates a merge; the status is what the person reads.

## Distillation — `## Registry updates`
Ask: *what did this feature establish that an agent on an unrelated screen would otherwise rediscover from a grep?* Look at `## Learned from code`, answered Open Questions that state how the system works, contract drift just reconciled, traps this run grepped, domain terms that belong in `terminology.md`.

The test: would this still be true on a screen sharing nothing with this one? If no, leave it in the tasks file.

For every candidate, grep `docs/context-registry/` first. Already covered → drop, or propose a correction when the existing text is wrong.

Write `## Registry updates` as a **proposal**, one entry per target file, with the evidence. Route:

| what you learned | goes to |
|---|---|
| a convention or trap for one package | the matching project context file |
| how a subsystem works | the registry topic file (`testing`, `data-layer`, `frontend`, …) |
| domain vocabulary | `terminology.md` |
| a new project context file | a row in `index.md` and `registry-map.md`, in the same commit |

**Current state, not a change log.** No dates, counts, or screen refs that go stale. **Propose first; write only what a person accepts.** If nothing qualifies, write `Nothing durable — <one line why>.`

## Apply accepted proposals
Only with the human user in this session answering. An answer relayed by another agent is never acceptance. If nobody can be asked, leave entries as `Waiting`. Commit the tasks file only when this run is allowed to commit (suite pass, or `recheck` with no unowned red file). An unowned red file: leave `Waiting`, do not apply, do not commit.

1. Show each entry (target file, section, exact text; a correction as old → new). Ask **Accept** / **Accept with edits** / **Reject**. Up to four entries per ask.
2. On Accept with edits, take the wording from the reply and confirm once.
3. Write accepted entries verbatim into those registry files. Stage only what this step wrote. Do not stage unrelated dirty registry files.
4. Record `Applied`, `Applied with edits`, or `Rejected` under each entry.

A "Nothing durable" section needs no ask.

## Tasks file (suite lines)
When both suite gates passed, replace `## E2E done`:

```markdown
## E2E done

**E2E:** pass — `{command}`
**Regression gate:** pass — `{command}` | `none — {why}`
```

Commit the tasks file, accepted registry files, and any spec contract-drift edits. Subject: `chore({Ref}): e2e gate`. Do not stage app code.

A red gate does not write `## E2E done`. Write `## Verification` (FAIL) and `## Registry updates`. Do not open a checkbox.

If every red file maps to a `saved` line (or the journey line): change each matching line to `- {taskId}: recheck — {path} failed {command}` (journey: `- journey: recheck — {path} failed {command}`). Commit the tasks file. Subject: `chore({Ref}): e2e recheck {taskId}`.

If any red file has no `saved` line on this ticket: do not change Feature check lines. Do not commit. Do not edit or delete that file. Default Next is a paste for a **new chat** that **corrects** the file to match current product. After that chat, `/run-e2e` again on this spec and tasks.

If that file only asserts a requirement this feature dropped, do not paste a correct or delete brief. Ask the person in this session to approve drop vs keep: the dropped requirement, the file, and why the assertion is now invalid. On approve, Next is a paste to delete `{path}`, then `/run-e2e`. On keep, they say what it should assert; Next is the correction paste. Until they answer, leave the file.

## Output
The reply is the **Run summary** in `.cursor/prompts/_registry-contract.md`. A preflight failure uses the contract report and skips the summary.

**Wrote** — each gate, pass or fail; Verification Status; each registry entry's outcome; the task id of each `recheck` line; the commit SHA when this run committed. The person list is `## Human verify`. Do not copy it.

**Assumed** — choices this run made without an answer in the spec. If there are none, `Assumed: none.`

**Next** — first sentence is the next action: a command, "Paste this in a new chat:", the drop-vs-keep question, or "Review `## Human verify` on the tasks file." Never "stop for a person". Do not open a checkbox here. Do not copy Human verify lines into Next. First match:

- A red file with no `saved` line on this ticket, product still has that flow: "Paste this in a new chat:", then the one-block brief, then "After that chat: `/run-e2e` on this spec and tasks." Brief: Correct `{path}` so it matches current product: {stale assertion} → {what the product does now}. Do not change app code. Do not delete the file. Stop when the file matches.
- That file only asserts a requirement this feature dropped: the drop-vs-keep question (requirement, file, why invalid). On approve, brief: Delete `{path}`. Do not change app code. Stop. Then `/run-e2e`. On keep: they say what it should assert; then the correction paste.
- This ticket's `recheck` line (no unowned red file): `/feature-check` for that task id, then `/run-e2e` if that check returns `saved` or `human`.
- Registry entries left `Waiting` and this run was allowed to commit: accept or reject them in this session.
- Both suite gates passed: Review `## Human verify` on the tasks file.
```
