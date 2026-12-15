# Task loop — shared bootstrap

Included by Phase 3–6 prompts, `/feature-check`, and the orchestrator. **User provides only two paths** — everything below is derived by the agent. This file is the single source for task pick, resume, ordering, and the agent-written sections; prompts point here instead of restating it.

| User input | Example |
|------------|---------|
| `{{SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TASKS_PATH}}` | `docs/tasks/{role}/A01b-tasks.md` |

**Identifiers:** `{Ref}` = spec `## Metadata` → `Ref` (e.g. `A-01b`). `{RefKey}` = `{Ref}` with hyphens removed (`A01b`). EARS IDs are `R-{RefKey}-##`; task IDs are `{RefKey}-N`.

**Entry:** `/run-task` ([phase-3-5-orchestrator.md](./phase-3-5-orchestrator.md)), `/feature-check` ([../skills/feature-check/SKILL.md](../skills/feature-check/SKILL.md)), or `/run-e2e` ([phase-6-e2e.md](./phase-6-e2e.md)).

**Preflight first:** [_registry-contract.md](./_registry-contract.md). Missing core files, Stack config, or a needed topic file → stop and report.

---

## Derive (do not ask the user)

Read `{{SPEC_PATH}}` and `{{TASKS_PATH}}` first, then resolve:

| Field | Source |
|-------|--------|
| **Screen ref** | Spec `## Metadata` → `Ref` |
| **Feature branch** | Tasks file header `**Branch:**` |
| **Current task** | First `- [ ] ### {RefKey}-N` under `## Tasks` (file order), unless `## In progress` pins a `Task` |
| **Task meta line** | The `R-…` line immediately under that `###` header |
| **Mode** | Per package. Match each package named in the header against Stack config `modes`. A meta `mode:` applies only when the header names one package; when the header names more than one, ignore it and look up each package. A missing `modes` key or a named package with no mapping → infer per `_registry-contract.md` when the package matches a role pattern there, and name it in the run summary. A package that matches none of those patterns → stop and ask |
| **Covers EARS** | Parse `covers` from meta line; full text in `## Task brief` (orchestrator) |
| **Packages touched** | Packages named in the header, plus any package tagged on a meta artifact |
| **Retry count** | `## In progress` → `Retries` for current task; default `0` |
| **Last REVISE notes** | `## In progress` → `Notes` (if present) |
| **Gates** | `## Task brief` **Gates**; else Phase 2 global defaults (Stack config `unit_test` per meta `tests` file, then `typecheck` per package) unless meta has `gates:` |
| **Tests** | Meta `tests` (comma-separated) or legacy singular `test` — all files are gate + audit scope |
| **Dev smoke** | Orchestrator-written brief bullet **Dev smoke** (URLs + viewports). The task run does not open a browser. `/feature-check` reads the registry `dev-smoke` topic, not this bullet |
| **Feature check** | `## Feature check` line for this task: `saved`, `recheck`, `fail`, `human`, or absent |
| **Task commit** | SHA of the parent `/run-task` commit for this `{taskId}` — see **Task commit** under `## Completed`. `/feature-check` uses `{sha}^!` |

**Dev smoke:** the task run decides whether a brief gets a **Dev smoke** bullet, using the rules in [phase-3-5-orchestrator.md](./phase-3-5-orchestrator.md). Everything product-specific — which tasks qualify, URLs, viewports, checklist — lives in the product registry topic `dev-smoke` ([_registry-contract.md](./_registry-contract.md)). It is never copied into ai-rules. No such registry section → no bullet. The task run records the bullet and does not open a browser. The parent deletes the brief on DONE. `/feature-check` reads the registry `dev-smoke` topic, not the brief. `/feature-check` is the spec check for screen tasks and API tasks. The server command comes from Stack config `dev_server`, or is deduced there on first use when a screen task's `scenario_test` needs a server already running.

**Path mirror (Phase 2 only):** when `{{TASKS_PATH}}` omitted, derive from spec: `docs/screens/{role}/…` → `docs/tasks/{role}/{RefKey}-tasks.md`.

### Pick, resume, order (one definition)

1. **Resume:** if `## In progress` names a `Task` that is not `- [x]` and not under `## Blocked`, use that task and its `Phase` — no auto-pick, **no reconciliation**. Legacy phases map: `3a`/`3b`/`4a` → `BUILD`; `4b`/`5` → `REVIEW`.
2. **Pending check:** a `- [x]` task has no `saved` or `human` line (the line is missing, `recheck`, or `fail`) → do not pick. Next is `/feature-check`.
3. **Blocked:** current task listed under `## Blocked` → stop; a human must remove the entry first (removing it grants a fresh retry budget).
4. **Pick:** otherwise the first `- [ ]` under `## Tasks`. None left, and every task is `saved` or `human` → next is `/run-e2e`.
5. **Ordering:** every task above the current one in `## Tasks` must be `- [x]`, else stop (ordering violation).

**One task, then the check:** after the parent commits a DONE review, the session stops. It does not pick another task. Next is `/feature-check`. That run grades one task: the last `- [x]` whose line is missing, `fail`, or `recheck`. When that line is `saved` or `human` and a `- [ ]` remains, next is `/run-task`. When every task is `saved` or `human`, next is `/run-e2e`.

**Reconciliation (orchestrator only, fresh pick only):** compare the unchecked task to the code and working tree on `**Branch:**`. Verdicts: `NEEDS_BUILD` | `NEEDS_REVIEW` | `ALREADY_SHIPPED` | `STOP_BRANCH_DRIFT`. A `## Feature check` line `- {taskId}: fail` for this task is `NEEDS_BUILD` even when the tests are green and the change is committed. Full rules: [phase-3-5-orchestrator.md](./phase-3-5-orchestrator.md) § Reconciliation.

**Pass context:** the build pass runs in the session that read the spec. The review pass is a fresh subagent that did not see that build. Both read `## Task brief` first, then the spec sections and code paths it cites. Brief **Acceptance (must test)** is binding for test gating to the same degree as meta `covers`. Acceptance is the task's Try and See lines, plus a Layout state only when that line is the one that reaches it.

---

## Task checkbox format (Phase 2 output)

```markdown
- [ ] ### A01b-0 — shared-types + api-client + *-frontend: {what ships}
R-A01b-01,15 · + `path.ts` (shared-types) + `path.ts` (api-client) ~ `page.ts` (*-frontend) · tests `file.test.ts` (api-client), `page.test.ts` (*-frontend)
Try: {the one action}. See: {the one result}. Contract: {the stored shape or named response this outcome uses}.
```

The third line is required (`Try`, `See`, `Contract`). Mode is not a meta token; each package's mode comes from Stack config `modes`. On a task that names more than one package, tag each artifact and test file with its package.

Legacy meta may use singular `test` — treat as one-file `tests`. A legacy header that names one package may still carry `mode:`.

- `- [ ]` = pending · `- [x]` = done (flipped by the parent when the reviewer returns DONE) · task stays `- [ ]` when BLOCKED
- Checkbox on the same line as `###` header; meta line(s) follow indented or on next line

---

## Agent-written sections (`{{TASKS_PATH}}` only)

All loop output lives in the tasks file. Do not create separate log files.

### `## Task brief` (orchestrator — before BUILD or REVIEW)

Distilled context for the current task. Place **after** `## Tasks` and **before** `## In progress` (if present). The task run writes it before the build or review pass. The parent deletes it on DONE and keeps it on REVISE and on BLOCKED. Template: [phase-3-5-orchestrator.md](./phase-3-5-orchestrator.md) § Task brief.

### `## In progress` (maintain during BUILD / REVIEW)

```markdown
## In progress

**Task:** A01b-0 · **Phase:** BUILD · **Retries:** 0 · **Mechanical:** no

**Notes:** {REVIEW findings on REVISE, or the feature-check fail sentence, or empty}
```

- **Phase:** `BUILD` or `REVIEW` only
- **Mechanical:** `no` until the parent applies the one mechanical round, then `yes`. A resume that already says `yes` does not apply another round. A mechanical finding then is a behaviour miss.
- Increment `Retries` on each behaviour miss (max 3 per task). A clean audit is DONE even when Retries is already 3.
- Replace `Notes` with reviewer findings on a behaviour miss, or with the feature-check fail sentence when that line caused `NEEDS_BUILD`. Clear Notes on DONE.
- Delete `## In progress` and `## Task brief` when the parent commits a DONE review

### `## Completed` (append on REVIEW DONE — audit log)

Short commit record; checkbox `- [x]` is the source of truth for “done.”

**Commit:** edits to `{{TASKS_PATH}}` (checkbox, `## Completed`, delete `## In progress` + `## Task brief`) **must** be staged in the same commit as task code + registry.

**Handoff fields.** The reviewer returns **Shipped**, **Review focus**, and **Human look**. The parent writes **Patterns** (at most 3 conventions from the diff) and **Touch** (the packages on the task header). See [phase-3-review.md](./phase-3-review.md) § Parent commit.

```markdown
### A01b-1 — done
**Shipped:** …
**Review focus:** …
**Human look:**
- New types: `{Name}` in `path/file.ts`
- New saved keys or fields: none
- New public functions: `{name}` in `path/file.ts`
**Patterns:** … (max 3 — agent conventions)
**Touch:** {packages touched}
```

Each Human look list is names plus files, or the single token `none`. Fill it from the task diff per [phase-3-review.md](./phase-3-review.md) **Human look** — same text in the commit body.

**Task commit (for `/feature-check`):** the parent subject is `feat({Ref}): complete {taskId}` or `chore({Ref}): close out {taskId}` ([phase-3-review.md](./phase-3-review.md) § Parent commit). Resolve the SHA from `git log` on `**Branch:**` — the first commit whose subject contains `complete {taskId}` or `close out {taskId}` where `{taskId}` is followed by space, `—`, `(`, or end of line (so `A01b-1` does not match `A01b-10`). Range is `{sha}^!`. If none, **stop and report**. Do not use HEAD or the whole branch. Do not store the hash in this block (it is unknown until after `git commit`).

### `## Code fit` (Phase 2 — locked before the loop)

One mermaid flowchart above `## Tasks`. Nodes are the layer roles this screen touches; each label is role, **exists** / **extend** / **net-new**, and a path when one exists. Checkbox order under `## Tasks` is the execution order. The loop does not redraw this diagram and does not delete it when writing `## Task brief`, `## Completed`, `## Feature check`, `## Human verify`, `## Scenarios`, `## Learned from code`, `## Verification`, `## Registry updates`, or `## E2E deferrals`. Leave the `**Design final:**` line under the title in place. Spec `## Code shape` stays the contract picture (packages and members, no source paths). This section is the layer inventory with paths. Do not redraw either one. They must not disagree on which packages the screen touches.

### `## Feature check` (`/feature-check`)

Written by `/feature-check`, not by the build. One line per task. A run writes or replaces the line for one task: the last `- [x]` whose line is missing, `fail`, or `recheck`. Other lines stay. `/run-e2e` may change a `saved` line to `recheck` only when that saved file is red and every red file on this run maps to a `saved` or journey line. An unowned red file (no `saved` line on this ticket): Verification only; Feature check lines stay. The journey line is written on the run where no `- [ ]` remains and every task line is `saved` or `human`.

- `- {taskId}: saved {path}` — a screen task or an API task. The real behaviour matched the spec. The test is kept. An injected failure is not in that file.
- `- {taskId}: recheck — {path} failed {command}` — `/run-e2e` writes this when that saved file is red and every red file on this run maps to a `saved` or journey line. The checkbox stays `- [x]`. `/feature-check` grades this task when it is the last `- [x]` that is not yet `saved` or `human`. A journey file uses `- journey: recheck — {path} failed {command}` and has no task id. The journey line is graded only when every task line is `saved` or `human`.
- `- {taskId}: fail — {what the spec said and the run did not show}` — `/feature-check` sets that task to `- [ ]` in the same commit. No other step opens the box. `/run-task` then takes it as `NEEDS_BUILD`, even when the unit tests are green, and copies the fail sentence into **Notes**. The parent deletes this line on DONE. If a fail line is still on a checked task, `/run-e2e` stops and **Next** is `/feature-check`.
- `- {taskId}: human — {reason}` — this task cannot be checked here. The reason is why. `/run-e2e` may proceed. The case stays on `## Human verify`.

### `## Human verify` (`/feature-check`)

One line per case a person must run. The line starts with the task id, then the reason the agent cannot be trusted, then the file. A run replaces lines for the task it graded and leaves the other lines. Reasons: the run passed only because a mock answered, a real account is required, a real device is required, a server error has no error state the spec names, or a `## Scenarios` row is `human`. This is the only person list. `/run-e2e` maps remaining rows; it does not write a second list. Omit the section when no lines remain.

### `## Scenarios` (`/feature-check`)

Written by `/feature-check` for the task it graded. One `### {taskId}` heading, then the P0/P1/P2 tables and the completeness ledger from [qa-scenarios.md](../skills/feature-check/qa-scenarios.md). Row shape: [scenario-rows.md](../skills/feature-check/scenario-rows.md). A later run for the same task **replaces** that heading. Other tasks' headings stay. `/run-e2e` reads the whole section; it does not rewrite rows.

```markdown
## Scenarios

### A01b-0
P0–P2 tables, then **Needs no QA** and **Cannot be tested as-is**.
```

### `## Learned from code` (BUILD, and `/run-e2e` distillation)

One bullet per fact the code taught that the spec and registry did not already state. BUILD appends when it greps or reads code to learn a behaviour. Do not log a change this ticket made. Current state, not a changelog. `/run-e2e` reads this list for registry proposals. Omit the section until the first bullet.

### `Red run:` (under the task, BUILD)

On a `tdd` package with a behavioural assertion, BUILD writes one line under that task after the tests exist and fail, before implementation:

`Red run: <n> test(s) failed before the code — <what failed, in one line>`

A skip (config-only, wiring, no Acceptance list and no `covers` behaviour) writes `Red run: skipped — <reason>`. A task with **Acceptance (must test)** or a behavioural `covers` ID may not skip. On retry, keep an existing `Red run:` line; if none exists and tests already pass, write `Red run: kept — tests already present on retry`. `/run-e2e` notes a missing line only on `tdd` behavioural tasks, and never treats it as FAIL. `ui` tasks have no `Red run:` line.

### `## States not reached` (Phase 2)

One bullet per visible Layout state that no task's Try line reaches, with the reason. Omit the section when every visible state is some task's See, and when Layout has no visible states.

### `## E2E deferrals` (Phase 2 + task-list edits)

One imperative bullet per task, the outcome a person tries, in the same edit as that task. Also add the viewport bullet when spec Layout has a **Responsive** section, and the breadcrumb bullet when the route nests under a nav item. `/feature-check` covers that task's bullet with that task's saved test. It writes the extra script for a bullet that crosses tasks only on the run where no `- [ ]` remains and every task line is `saved` or `human`. **No silent drops:** `/run-e2e` maps every remaining bullet to a saved test, a journey script, or an existing `## Human verify` line. A `human` task's bullet is Pending, not FAIL. A bullet that maps to none of those, and whose task is not `human`, is a verification failure. A bullet that goes away says why on its line.

### `## Verification` (Phase 6 — `/run-e2e`)

**Replaces** prior `## Verification` on the same feature branch. First lines are status:

```markdown
## Verification

Status: PASS | FAIL
Blocking: <each verification failure, one line> | `none`
Pending: <Human verify and human scenario rows still open> | `none`
Notes: <rebase check skipped, or `none`>
```

Then: E2E deferrals table (every bullet, mapped), Acceptance coverage, requirements traceability, legacy parity, contract drift, the test subset that ran and **what did not run**, Red-run notes. FAIL means a verification failure in those sections. Pending items (Human verify, `human` tasks, `human` scenario rows) do not make it FAIL. See [phase-6-e2e.md](./phase-6-e2e.md).

### `## Registry updates` (Phase 6 — `/run-e2e`)

**Replaces** prior `## Registry updates` on the same feature branch. Proposals for durable memory in `docs/context-registry/`. One entry per target file. Written **before** the person accepts. Under each entry after the ask: `Applied (<commit>)`, `Applied with edits (<commit>)`, `Rejected: <reason>`, or `Waiting`. A ticket that taught nothing durable still has this section: `Nothing durable — <one line why>`. See [phase-6-e2e.md](./phase-6-e2e.md).

### `## E2E done` (Phase 6 — see [phase-6-e2e.md](./phase-6-e2e.md))

The suite run: `e2e_test` pass or fail, and the regression gate pass, fail, or `none`. **Replaces** prior `## E2E done` on the same feature branch. Written only when the gates passed. The person list stays `## Human verify`. `## Verification` is the ticket check; this section is only the suite commands.

### Pivot and rebase

- **Ticked boxes are frozen.** Regeneration of the tasks file rewrites unticked tasks only ([phase-2-task-decomposition.md](./phase-2-task-decomposition.md)).
- **A rebase after the last `/feature-check` commit voids those checks.** `/run-e2e` greps the tree for names this feature removed or renamed, fixes hits in product code (a test-file hit is not edited here; `/run-e2e` uses the unowned-file Next), and re-runs the affected tasks' gates before recording `## Verification`. While the branch is unpushed, fold a fix into the task commit that did the removal; once pushed, a new commit, and a line in `## Learned from code` that the earlier task commits do not pass on their own.
- **Design changes after `**Design final:**`** — re-run `/run-design`, then `/run-decompose`. Keep ticked tasks; rewrite the unticked tasks the change affects; append tasks for UI already built. One line in `## Learned from code`.
- **Never** delete the spec or tasks file and start over. A downstream error invalidates nothing upstream of it.

### `## Blocked` (append on REVIEW BLOCKED)

Entry records `Retries`, what was tried, and the human action. Task checkbox stays `- [ ]`; changes stay in the working tree. Keep `## Task brief`. Delete `## In progress` so the next pick is fresh. Human fixes, **removes the entry** (that grants a fresh retry budget), then re-runs `/run-task` (which reconciles and will route to REVIEW if the work is complete but uncommitted). On that fresh pick, refresh **Reconciliation** and keep **Acceptance** when the brief is already for this task.

---

## Conventions (BUILD reads brief; orchestrator reads these when writing brief)

- `docs/context-registry/index.md` → `summary.md`, `terminology.md`, `registry-map.md`, `maintenance.md`, `workflow.md`; then rules + project context per index read order
- For each package in task meta, read the applicable registry **Rules** (not only **In code**) — topics `frontend` / `data-layer` when UI or loaders are touched; exact files come from the product registry
- Registry topic `testing` — scoper rules when writing tests; shell breadcrumbs when a task adds nested shell routes
- Registry topic `frontend` — domain interpreters: orchestrator **Domain interpreters** brief bullet; BUILD/REVIEW extend the existing interpreter modules instead of duplicating rules in components (rich `ui-*`). Thin host-backed shells (only when Stack config `thin_host_shell: yes`): [_thin-host-shell.md](./_thin-host-shell.md).
- `.cursor/prompts/phase-2-task-decomposition.md` → global defaults (gates, failure policy, mode)
- Package `testing/*-queries.ts` (or the registry's scoper location) — import scopers; extend only when meta lists `scopers`
