---
name: feature-check
description: >-
  Grade the last checked task of one feature, screen or API. A fresh session
  grades that task against the spec. Derives a complete scenario list from the
  task's diff (every changed hunk accounted for; Expected from the spec), then
  keeps a check that runs without changing product code: a screen script via
  scenario_test, or an API test via unit_test. Injected failures (network error,
  server error, slow connection) are throwaway probes: run them, then delete
  them. Use when the user runs /feature-check, or when /run-task says the next
  step is /feature-check. The loop is /run-task then /feature-check until every
  task is saved or human. /run-e2e is next only then.
disable-model-invocation: true
argument-hint: "[spec path] [tasks path]"
---

# Feature check

The build does not write this exam, and this session did not build this task. Grade one task: the last `- [x]` under `## Tasks` whose `## Feature check` line is missing, `fail`, or `recheck`. Leave every other line as it is. When every task line is `saved` or `human` and the journey line is `recheck`, grade the journey. A task that touches a `ui` package is a screen task. A task that does not is an API task. Selectors, routes, and call shapes come from the code. The expected result comes from the spec. When they disagree, the spec wins and the task fails.

**Attach:** spec path + tasks path (e.g. `docs/screens/{role}/A-01b-example.md` and `docs/tasks/{role}/A01b-tasks.md`).

Section shapes: [_task-loop-common.md](../../prompts/_task-loop-common.md) `## Feature check`, `## Human verify`, and `## Scenarios`. Preflight: [_registry-contract.md](../../prompts/_registry-contract.md). Scenario derivation: [qa-scenarios.md](qa-scenarios.md). Row shape: [scenario-rows.md](scenario-rows.md).

## Preflight

Follow `.cursor/prompts/_registry-contract.md` for `/feature-check`: core registry files, Stack config `unit_test`, spec + tasks, topic `testing`. When any task maps to `ui`, also `scenario_test` and `e2e_dir`. Anything missing → **stop and report**. Next for E2E gaps: `/wire-e2e-preflight` in the product repo (not this skill).

## Bootstrap

Read `.cursor/prompts/_task-loop-common.md`. Derive screen ref and app from spec `## Metadata`.

## Preconditions (stop if any fail)

1. `## In progress` present → stop. Finish that task first. Next is `/run-task`.
2. No `- [x]` under `## Tasks` → stop. Next is `/run-task`.
3. Every `- [x]` task is `saved` or `human`, a `- [ ]` remains, and the journey line is not `recheck` → stop. Next is `/run-task`.

## What to read

1. Spec: `## Summary`, `## States`, `## Layout`, `## Requirements`, API contracts.
2. The task this run grades: its Try line, See line, and Contract.
3. The code in **this task's commit** (`{sha}^!`, same SHA as Scenarios). Do not read later tasks' commits as this exam.
4. Registry topic `testing` — saved screen-file shape.
5. Registry topic `dev-smoke`, when a task maps to `ui`. Read that topic. Do not read `## Task brief`. The task run deletes the brief before this skill starts.

The builder's tests are not the exam. Do not change an assertion so it matches the current code.

## Scenarios (before the exam)

Read [qa-scenarios.md](qa-scenarios.md) and [scenario-rows.md](scenario-rows.md). Derive the list from **this task's commit** (SHA from [_task-loop-common.md](../../prompts/_task-loop-common.md) **Task commit** — `{sha}^!`). If that SHA cannot be resolved, **stop and report**. Do not use HEAD or the whole branch. Expected from the spec. Completeness ledger for every file in that commit. Fresh-agent check of the list: wait for it. Skip the subagent only for a handful of files in one package. If the subagent does not answer, write **not reviewed** under that task's `## Scenarios` heading and still sit the exam.

Write or replace `## Scenarios` → `### {taskId}` in the tasks file. Then sit the exam.

## Breaks

Before the first run, list the breaks. No fixed count.

- Every P0 and P1 `browser` or `api` row in `## Scenarios` for this task.
- Every failure, empty, and abandon state named in `## States`, `## Layout`, or the task Contract, when this task can trigger it.
- Any extra break the code will actually trigger. Name the file.

Skip a break this task cannot trigger. A `human` scenario row is not a break here — it goes to `## Human verify`.

## Screen task

A task whose header maps to `ui`.

Write the saved script from the spec, then run it with Stack config `scenario_test` (`{app}` from spec Metadata, `{file}` the script). Do not invent a command. The script performs the Try line and asserts the See line, every P0/P1 `browser` row for this task, and every break a person can reach without an injected failure.

When the testing topic says this command needs a server already running, start Stack config `dev_server` first. When `dev_server` is missing, deduce it per `_registry-contract.md` (**Deduce, then record**). A `scenario_test` command that starts its own server does not get a second server. When the server cannot be started, that task is `human` with the reason. Do not leave it without a line.

One file per passing screen task, under `e2e_dir`. The testing topic names the shape. When it does not, stop and report. Do not copy an existing spec. Do not invent a directory.

When Layout has a **Responsive** section, that same file asserts the narrow and wide outcomes the testing topic names. When the route nests under a nav item, that same file asserts the shell breadcrumb. Do not add a second file for either.

Do not put an injected failure in that file. A network error, a server error, or a slow connection is a throwaway probe, below.

## API task

A task whose header does not map to `ui`. Do not open a browser. Do not write a `scenario_test` file.

Write a test that performs the Try line and asserts the See line, the Contract, and every P0/P1 `api` row for this task. Do not change product code to make it pass. Mirror an existing test in that package. Run it with Stack config `unit_test`. Keep the file. When the package has no test to mirror, that task is `human` with the reason. Do not leave it without a line.

A green run of the builder's own test file is not a pass. Do not put an injected failure in the kept file.

## Throwaway probes

Use a probe when the check injects a failure the product does not hit on its own: a network error, a server error, or a slow response. This includes those breaks on a screen task.

1. Write a short probe beside the task's tests. Mirror the shape of an existing test in that package. Force the failure the spec names: the call rejects, or it returns the error the contract names. When the package has no test to mirror, that task is `human` with the reason. Do not invent a test runner. Do not leave the task without a line.
2. The expected result comes from the spec. Run the probe with `unit_test`.
3. Delete the probe whether it passed or failed. Do not commit it. Do not copy it into the saved screen script.
4. The spec names that result and the probe does not show it → the task fails.
5. The spec names no error state, and an injected server error shows nothing → do not invent a message. Add a **Human verify** line: no error state for a server error, and the file that handles that call. The real screen script or API test may still be saved.

A dev-smoke checklist item this run did not assert goes under **Assumed**. It does not fail the run. A device or real-account checkpoint the registry names goes to **Human verify**.

## Journey

Read `## E2E deferrals` only when this run leaves no `- [ ]` and every task line is `saved` or `human`, or when the journey line is `recheck`. A bullet a `saved` test already covers needs nothing else. A bullet that crosses tasks, so no one saved test covers it, gets one extra script under `e2e_dir`. Same rules as a screen task. Record `- journey: saved {path}` in `## Feature check`. When the journey line is already `saved`, leave it. When no bullet is uncovered, do not write that line. When a `- [ ]` remains, skip this section.

## Record

Write or replace this task's line in `## Feature check`. Leave every other line. One of the three below. When the journey script was written, add or replace the journey line after the task lines. A journey recheck replaces only the journey line.

- `- {taskId}: saved {path}` — a screen task or an API task. The real behaviour matched the spec. The test is kept. An injected failure is not in that file.
- `- {taskId}: fail — {what the spec said and the run did not show}` — set that task to `- [ ]` in this same edit. Delete the test this run created for it.
- `- {taskId}: human — {reason}` — this task cannot be checked here. Name the file. Always write at least one `## Human verify` line for that task (the same reason).

Write or replace this task's lines in `## Human verify`. Leave lines for other tasks. One line per case a person must do. The line starts with the task id, then the reason the agent cannot be trusted, then the file. Use a line when the run passed only because a mock answered, a real account is required, a real device is required, the server-error gap above applies, a `## Scenarios` row for this task is `human`, or this task's Feature check line is `human`. Delete this task's old lines when this run finds no such case **and** the line is not `human`. Omit the section when no lines remain. A saved test does not go on this list. A P0 `human` row still fails the task when the spec outcome cannot be checked at all and is not listed as a prerequisite in the ledger.

Commit the kept tests, the tasks file, and `workflow.md` when this run recorded `dev_server`. Do not commit a probe. Do not commit a test for a `fail` or `human` task. Do not stage app code the build owns. When this run wrote no line and no test, do not commit. Subject: `test({Ref}): feature check` when a test is committed. When no test is committed, subject: `chore({Ref}): feature check`. Do not start `/run-task` or `/run-e2e` in this session.

## Output

The reply is the **Run summary** in `.cursor/prompts/_registry-contract.md`. A preflight failure uses the contract report and skips the summary.

**Wrote** — each task id this run graded, as `saved`, `fail`, or `human`, the human lines, and the commit SHA when this run committed. A recheck names only those task ids.

**Assumed** — dev-smoke items this run did not assert. If there are none, `Assumed: none.`

**Next** — `/run-task` when a `- [ ]` remains, including when this run opened the checkbox. That run treats the fail line as not shipped, even when the unit tests are green, and its next command is `/feature-check` for this task. `/run-e2e` when every task is `saved` or `human` and no line is `fail` or `recheck`. Another `recheck` or missing line still on an earlier task: next is `/feature-check`. A journey `fail` has no checkbox. Next is a person, and the line names what the spec said.
