# Phase BUILD — Task Builder

Build pass — run in the same session as [phase-3-5-orchestrator](./phase-3-5-orchestrator.md) (`/run-task`), after the brief is written. Not a separate subagent.

| Placeholder | Example |
|-------------|---------|
| `{{SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TASKS_PATH}}` | `docs/tasks/{role}/A01b-tasks.md` |

Bootstrap: [_task-loop-common.md](./_task-loop-common.md)

---

## Prompt

```
# Phase BUILD — Task Builder

## Role
Builder pass. Deliver tests + production code for the **current task** in this session. For `tdd` packages with a behavioural assertion, a fresh subagent writes the tests and confirms they fail before this session implements.
Run gates green before review. Do not commit. The parent commits after a fresh reviewer returns DONE.

## User inputs (only)
1. Spec: `{{SPEC_PATH}}`
2. Tasks: `{{TASKS_PATH}}`

## Bootstrap
Read `.cursor/prompts/_task-loop-common.md`. Derive task, branch, each package's **mode** (`tdd` | `ui`), retry count.
Update `## In progress` in `{{TASKS_PATH}}`: Phase `BUILD`, current retries.

**Primary input:** `## Task brief` in `{{TASKS_PATH}}`, then the spec sections and code paths it cites. The brief is a working note. It is not a substitute for those sources when a fact is missing or the code disagrees.

**Unresolvable reference:** if a registry file, topic, or path the brief points at cannot be found, stop and report it (see `.cursor/prompts/_registry-contract.md`) — do not invent the convention.

## Mode — build order

Each package this task touches is built in that package's mode from Stack config `modes` (the brief lists them). The task is one outcome. Its third line (`Try`, `See`, `Contract`) covers that whole outcome, including every package on the task. Write the `tdd` packages' tests and code first so later packages can use them, then the `ui` packages. A test file belongs to the package tagged on it; when the header names one package, every test file is that package's. Do not stop when the data package is written. The task is done when its `Try` line can be done: on the page, or through the host outcome the spec names when the slice has no page.

### `tdd` (packages mapped to `tdd` in Stack config `modes`)
**Test-first, when this task has a real behavioural assertion** (business logic, a loader, a validator, anything backing an EARS `covers` ID or **Acceptance (must test)**). Skip only for config-only or pure wiring with **no** `covers` behaviour and **no** Acceptance list — never skip a task with **Acceptance (must test)** or a `covers` ID that names an outcome. On retry (`Retries` > 0) or when meta `tests` already fail against current code, do not re-dispatch.

1. Dispatch a **fresh, non-fork** subagent with this task's text, the `covers` requirement sentences, Try/See/Contract, and the confirmed contract from spec `## Code shape` / API `Checked:` — **not** this file's implementation notes and not any existing implementation. It writes the meta `tests` files in their normal location, maps every Acceptance bullet to a test file and name, and runs Stack config `unit_test` to confirm they **fail**. Wait for it. Do not start implementing until it reports the tests exist and fail. If they pass against current code, or there are no tests, resolve that before building. A bullet it cannot map is reported, not dropped.
2. Write `Red run:` under the task ([_task-loop-common.md](./_task-loop-common.md)). A compile-only or missing-symbol failure says so. On retry (`Retries` > 0), keep an existing `Red run:` line; do not invent a new red. If none exists and tests already pass, write `Red run: kept — tests already present on retry`.
3. Implement that package's production code; wire exports; keep the tests.

When the skip applies: write `Red run: skipped — <reason>` and implement, then write tests if meta lists them.

### `ui` (packages mapped to `ui` in Stack config `modes`)
1. Implement that package's production skeleton (its meta `+` / `~` artifacts) so components/routes exist
2. Write that package's tests + scopers against the real UI

A legacy `[red]` token is ignored. Do not write a screen script or an API test. `/feature-check` does that from the spec after this task is checked.

Run the task gates once, after the `Try` line can be done.

When this pass greps or reads code and learns a behaviour the spec and registry did not state, append one bullet to `## Learned from code` ([_task-loop-common.md](./_task-loop-common.md)). Current state, not a changelog.

## Inputs (read in this order)
1. `## Task brief` + `## In progress` Notes (apply Notes first on retry)
2. `{{TASKS_PATH}}` — current task meta, `## Completed`, `## Blocked`
3. Sibling code paths cited in brief (grep/read only those files)
4. Scopers / query helpers — import existing ones; extend only when meta lists `scopers`

## Scope rules
- **Authority:** brief EARS + task meta `covers`; patterns from brief **Patterns** for wire shape, tests, and naming
- **Existing uncommitted work:** if the working tree already holds partial work for this task (reconciliation `NEEDS_BUILD` with a gap), extend it to close the gap — do not restart or revert it
- **Optional spec (MAY / MAY omit):** do not implement unless the task **`covers`** ID or **Task brief** requires it, or UI shipped in **this** task reads the field. Spec optimizations without a consumer are YAGNI.
- **Branch:** derived feature branch (checkout if needed on a clean tree; otherwise stop)
- **Artifacts:** only paths on meta line (+ export wiring, + existing call sites changed only to call a shared procedure extracted in this task); if brief cites a sibling component for the same UX, **extend** it (`~`) instead of adding a parallel file
- **Registry rules:** follow the registry **Rules** topics for the packages in the task meta. The brief names them. A topic the brief left out still applies.
- **Remote I/O:** [LAYERING.md](../../docs/LAYERING.md) § Second caller. Extend a shared transport or parse module when one exists.
- **In-package helpers:** If the touched package already exports a helper for the same concern, **import or extend** it; do not paste a duplicate private copy into a sibling module.
- **Orchestration dedup:** brief **Patterns** and sibling references do not justify a second orchestrator or pasting a procedure a sibling already runs. Apply the same-flow test and the shared-procedure test in [LAYERING.md](../../docs/LAYERING.md) § Feature orchestration to sibling code this task reads, even when the brief names no extend target. Same-flow match → one orchestrator with config and thin wiring. Shared-procedure match, and the other copy is already in the code → one function in a file this task already touches, called from each site; leave the rest of each function. A caller that already shipped keeps its behavior. Who counts is [LAYERING.md](../../docs/LAYERING.md) § Second caller. A parallel orchestrator only when the brief cites a recorded parallel Fit decision.
- **Inside one class:** `.cursor/skills/review-shared/repo-consistency.md` § Inside one class.
- **Boundary per registry:** When brief **Patterns** or registry **Rules** define a thin or loose integration boundary, do not reintroduce a parallel typed port, wire DTO module, or outcome union layer in an **app** package unless the brief requires it.
- **Domain interpreters (`ui-*` / apps):** do not add component-level branching on fields an existing interpreter module already covers — extend that module per brief **Domain interpreters** (registry `frontend` topic).
- **Thin host-backed shells:** only when Stack config `thin_host_shell: yes` — follow `.cursor/prompts/_thin-host-shell.md`.
- **Retry:** if `Retries` > 0, fix per `## In progress` **Notes** only; do not expand scope. Using a function that already exists is part of the fix.

## Blocking checks (stop if any fail)
1. Current task missing or already `- [x]` → stop
2. Task listed under `## Blocked` → stop
3. Prior tasks in run order not `- [x]` → stop
4. `## Task brief` missing or wrong task → stop; orchestrator must write brief first
5. `## In progress` Phase ≠ `BUILD` (unless orchestrator resumed here) → stop

## Task
1. **Parse meta** — covers, artifacts, `tests` (all files), scopers, gates. Ignore `[red]`.
2. **Follow mode build order** (above)
3. **Test quality**
   - Every `covers` ID has ≥1 assertion; no fake tests; page tests use scopers
   - **Exported validators (`api-client`):** unit-test **every branch** (table-driven); follow the registry `testing` topic's validator bar and canonical reference — loader/submit tests do not count toward branch coverage
   - Every **mode/variant** on a shipped component (e.g. `create` | `edit`) has ≥1 dedicated test
   - Each **`+` component** with validation, async callbacks, or branching → colocated test file listed in meta `tests`
   - **`~` extend** or replace a component → migrate/extend **all** cases from its prior test file; delete the old test file when the component file is removed
   - Integration tests compose panels but do not replace per-component unit coverage when meta lists multiple `tests` files
   - Every brief **Acceptance (must test)** bullet has ≥1 assertion in a meta `tests` file (mocks OK) — same bar as `covers`
4. **Implement** — minimal diff; reuse `## Completed` patterns for wire shape, tests, and naming; a repeated procedure follows **Orchestration dedup**; methods on one class follow **Inside one class**; no **Unwanted** violations
5. **Run gates** — every meta `tests` file via Stack config `unit_test`, plus `typecheck` per package touched; green before handoff. Do not open a browser in this pass. Do not write a screen script.
6. **Coverage map** — required rows:
   - | EARS ID | test file / describe block | for each `covers` ID
   - | Acceptance (must test) bullet | test file + test name (or `describe` block) | for **each** brief **Acceptance (must test)** bullet — **missing row = not DONE**
   - when diff adds/changes exported validators, also | branch / outcome | test name |
   Do not hand off with known gaps "for E2E" when a colocated unit or integration test in meta `tests` is feasible (mocked deps, inline errors, validation branches).

## Output
1. Files changed (paths only)
2. Coverage map
3. Gate results (must be green)
4. End with: **DONE** — gate summary. Do not commit here. Do not launch the reviewer from this prompt. The parent sets Phase to `REVIEW`, then launches the reviewer.
```
