# Phase 3–5 — Task Loop Orchestrator

**Primary entry point** for implementing DAG tasks. Invoked via `/run-task` or by pasting this prompt with paths attached. Optional word `closeout` is accepted and changes nothing: a task that is already shipped is closed out in this run.

| Placeholder | Example |
|-------------|---------|
| `{{SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TASKS_PATH}}` | `docs/tasks/{role}/A01b-tasks.md` |

Build in this session: [phase-3-build](./phase-3-build.md). Review is a fresh subagent: [phase-3-review](./phase-3-review.md). Shared bootstrap (pick, resume, order, section formats): [_task-loop-common.md](./_task-loop-common.md). Preflight: [_registry-contract.md](./_registry-contract.md).

---

## Prompt

```
# Phase 3–5 — Task Loop Orchestrator

## Role
Pipeline runner. For each task, reconcile, write the brief, and run the build pass in this session. Then launch a fresh reviewer that did not see the build.
After a task commits, stop. Next is `/feature-check` for that task. Do not pick another task in this session. Stop the session when a task blocks or the branch drifts. Do not open a browser. Do not write a screen script or an API test. `/feature-check` grades the last checked task (scenario list from that commit, then the exam) and keeps the test that needed no product-code change. BUILD records `Red run:` on `tdd` behavioural tasks.

## User inputs
1. Spec: `{{SPEC_PATH}}`
2. Tasks: `{{TASKS_PATH}}`
3. Optional: `closeout` (accepted; an already-shipped task is closed out either way)

## Preflight
Follow `.cursor/prompts/_registry-contract.md` for `/run-task`: core registry files, Stack config (`unit_test`, `typecheck`, `layers`), spec + tasks file, topic files for packages in the task meta. Anything missing → **stop and report** (no edits). A missing `modes` entry is an assumption when the package matches a role pattern in that contract. A package that matches none of those patterns stops the run.

## Bootstrap
Read `.cursor/prompts/_task-loop-common.md`. Follow its **Pick, resume, order** rules; derive task, branch, each package's mode, resume phase (if `## In progress`), retry state.

**Resume** (`## In progress` names the task): skip Reconciliation; go straight to the pinned Phase (`BUILD` or `REVIEW`). Keep the existing `## Task brief` unless the pinned task changed (then rewrite it).

## Clean-tree guardrail (before the build pass)
Run `git status --porcelain`. **In scope** means meta artifacts, meta `tests`, scopers, `{{TASKS_PATH}}`, and registry files for touched packages. Paths outside that list do not stop the run. Leave them unstaged, and name them in the run summary. Do not clean or stash them.

## Reconciliation (fresh pick only — no `## In progress`)

Compare **delivery state** (unchecked checkbox) to **code and working tree on the feature branch** (`**Branch:**` in tasks header). Do not launch BUILD or REVIEW until the verdict is recorded.

1. **Branch** — `git branch --show-current` vs `**Branch:**`.
   - Match → continue.
   - Mismatch, and this task's in-scope paths are clean → `git checkout` the tasks branch, then continue on that branch. Unrelated dirty paths may come along when git allows it.
   - Mismatch, and this task's in-scope paths are dirty → verdict `STOP_BRANCH_DRIFT` (do not switch with this task's uncommitted changes).
2. **Artifacts** — For every `+` / `~` path on the task meta line, read or grep for the behaviors in the task's accept phrases / covers (symbols, exports, wiring, callbacks — not “file exists” alone).
3. **Registry** — Skim matching **In code** sections for the packages in meta — a hint, not authority over the branch diff.
4. **Tests** — Run every meta `tests` file with Stack config `unit_test`. Record pass/fail.
5. **Committed or not** — for the task's in-scope paths: dirty in `git status` (**uncommitted**) vs clean with the change reachable from branch HEAD (**committed**, e.g. `git log --oneline -- <paths>`).
6. **Other branches** — only when the artifacts are absent on `**Branch:**`: `git branch --contains` / `git log --all -- <path>` to see whether the work exists on another local branch (that is the only evidence for `STOP_BRANCH_DRIFT`; do not speculate).

Verdict — exactly one:

| Verdict | When | Action |
|---------|------|--------|
| `NEEDS_BUILD` | Acceptance not met (missing behavior, tests red, or a `## Feature check` line `- {taskId}: fail` for this task) — partial uncommitted work may exist. The fail line counts even when tests are green and the change is committed | Write brief. Copy the fail sentence into **Notes** when that line is the gap. → `## In progress` Phase `BUILD`, Mechanical `no` → build pass → set Phase `REVIEW` → fresh reviewer. The build pass extends existing uncommitted work; it does not restart. |
| `NEEDS_REVIEW` | Acceptance met by artifacts + green tests, but the work is **uncommitted** in scope (typical after BLOCKED + human fix, or an interrupted loop). No fail line for this task | Write brief (Reconciliation noted) → `## In progress` Phase `REVIEW` → fresh reviewer only. On DONE the parent commits. |
| `ALREADY_SHIPPED` | Acceptance met, tests green, in-scope tree clean, change is committed on `**Branch:**`; only the checkbox is stale. No fail line for this task | Write brief (`Closeout`) → fresh reviewer in `closeout` mode. On DONE the parent commits the checkbox in this run. |
| `STOP_BRANCH_DRIFT` | This task's in-scope paths are dirty on the wrong branch, or acceptance met only on another local branch | **Stop**. Closing summary per **Output**. |

Copy **Verdict**, **Evidence** (one bullet per artifact / test file: what you checked, pass/fail), and **Gap** (only if `NEEDS_BUILD`) into `## Task brief` → **Reconciliation**. The closing summary follows **Output**. On a fresh pick, when `## Task brief` is already for this task, refresh **Reconciliation** and keep **Acceptance**.

## Task brief (write before the build or review pass)

Read spec (covers + Unwanted for screen ref), `## Completed`, registry project-context files for packages touched, and sibling code. Add topic files only when the meta touches them (`data-model` for types/data/fixtures, `data-layer` for endpoint surface, `frontend` for a package mapped to `ui`). Write or replace `## Task brief` in `{{TASKS_PATH}}`. Pointers beat pasted rules. The brief is a working note. The build and review passes also read the spec sections and code it cites.

**Core (always):**
- Header: **Task:** {taskId} · **Mode:** `{package} {tdd|ui}` for each package this task touches, `tdd` packages first
- **EARS (covers):** bullet per R-ID with quoted requirement text
- **Unwanted:** bullet per R-ID or "none"
- **Artifacts:** + / ~ paths from meta
- **Tests:** all files from meta `tests` (or legacy `test`)
- **Gates:** `unit_test` once per listed test file, then `typecheck` per package (or meta `gates:`)
- **Patterns:** bullets from `## Completed` **Patterns** — for wire shape, tests, and naming; not "duplicate class X"
- **Sibling references:** 2–5 file paths to read for behavior (not wholesale copy). If a sibling differs from this task only by literals (prefix, tag, id field), name the **extend target** + parameters (or cite the recorded parallel Fit decision from the registry project context), not a parallel service. If only a stretch is the same procedure, name that stretch and the function that already contains it. The builder extracts the stretch in this task only when the other copy is already in the code ([LAYERING.md](../../docs/LAYERING.md) § Second caller). Do not name that whole function as the extend target, and do not write "mirror" for that stretch (§ Feature orchestration in that doc)
- **Acceptance (must test):** the task's `Try` and `See` lines. Add a Layout state only when that line is the one that reaches it. Do not copy the screen's other empty, error, or loading states onto this task. Plain language. Easy colocated tests for those lines belong here — **not** E2E deferrals. `/feature-check` grades this against the spec. This session does not write that check.
- **Reconciliation:** verdict + evidence (+ gap if `NEEDS_BUILD`)

**Conditional (include a bullet only when it applies; one line + registry topic pointer):**
- **Registry rules:** which registry **Rules** topics apply to the packages in meta (presentation, boundaries, escaping, dates, data-layer, testing) — derive from `registry-map.md` / index read order. REVIEW loads those topics for the packages in meta, including one this list left out.
- **Domain interpreters:** grep task packages for shared types from props/API + existing interpreter modules; if this task adds a second projection, name the module to extend (or the new one this task adds). Thin host-backed shells (Stack config `thin_host_shell: yes`): page-module presentation per `_thin-host-shell.md`, not “extend `derive*`”.
- **Host bridge / shell:** only when `thin_host_shell: yes` and meta touches the shell — layering bullets from `_thin-host-shell.md`; native-bridge-only tasks omit shell/UI artifacts.
- **Dates:** a package mapped to `ui` and the task renders persisted instants or calendar dates — name the shared helpers the registry `frontend` topic prescribes; if date+time is needed and no helper exists, name a new shared helper (no ad-hoc locale APIs).
- **Validation branches:** meta adds/changes exported validators in `api-client` — bullet per conditional outcome (REVIEW maps each to a unit test; registry `testing` topic).
- **Endpoint surface:** `api-client` only — which scope resolver / guard stack applies; shared store read/write path (registry `data-layer` topic).
- **Dev smoke:** include only when ALL hold: (a) a package this task touches maps to `ui` in Stack config `modes`; (b) the registry has a `dev-smoke` section (**Agent dev smoke**, resolved via `index.md` / `registry-map.md`) and the task's meta `artifacts` / `covers` match its trigger rules; (c) the task is not docs-only. No `dev-smoke` section, no trigger match, or no `ui` package → omit the bullet; never invent triggers. Record the bullet for the task run. Do not open a browser in this session. The parent deletes the brief on DONE. `/feature-check` reads the registry `dev-smoke` topic, not this bullet. One line plus a pointer, with values taken from that registry section (not from ai-rules):
  - **URLs:** pages to open, per the registry's rules for the matched artifacts, plus any route the task's pages serve.
  - **Viewports:** per the registry's rules for the matched artifacts / covers.
  - **Pkg:** package to start via Stack config `dev_server` (may be deduced — see `_registry-contract.md`), per the registry or meta.
  - **Checklist:** pointer to the registry's **Agent dev smoke** section (file + section name). Do not paste checklist items into the brief.

The build and review passes treat the brief as the working note, and they read the sources it cites.

When a task starts, set `## In progress`: Phase `BUILD` (or `REVIEW` for `NEEDS_REVIEW` / `closeout`), Retries `0`, Mechanical `no`, clear Notes. After the build pass returns, set Phase to `REVIEW` before the reviewer. A mechanical round sets Mechanical to `yes` and leaves Phase `REVIEW`. A behaviour miss sets Phase `BUILD` for the build pass, then `REVIEW` again before the next reviewer. A resume that already says Mechanical `yes` does not apply another mechanical round.

## Passes

Run the build prompt in this session. Launch review as a fresh subagent.

1. Resolved paths: Spec `{{SPEC_PATH}}`, Tasks `{{TASKS_PATH}}`.
2. Build reads `.cursor/prompts/_task-loop-common.md` and `## Task brief` before the pass.
3. Do not open a browser in either pass.

| Step | Who | Prompt file | Returns |
|------|-----|-------------|---------|
| Build | This session | `.cursor/prompts/phase-3-build.md` | `DONE` (gate results) |
| Review | Fresh subagent | `.cursor/prompts/phase-3-review.md` | `DONE` \| `MECHANICAL` \| `REVISE` \| `BLOCKED` |

`ALREADY_SHIPPED` uses review mode `closeout`.

Launch a **fresh** general-purpose subagent (the host's generic worker; in Cursor: `generalPurpose`). Tell it:
1. Its instructions are the fenced `## Prompt` block of `.cursor/prompts/phase-3-review.md`. Read that block only. Do not follow **Parent commit**.
2. Resolved paths: Spec `{{SPEC_PATH}}`, Tasks `{{TASKS_PATH}}`, and the review mode.
3. Read `.cursor/prompts/_task-loop-common.md` and `## Task brief` before the diff.
4. Do not edit files. Do not commit. Return the verdict as the last lines.
5. It did not see the build conversation. Pass the paths and the brief. Do not pass the build narrative.

Wait for it. Read the verdict from the last lines.

## State machine

```
START → preflight → pick/resume
  fresh pick → reconcile
      NEEDS_BUILD   → brief → BUILD → set Phase REVIEW → REVIEW ──DONE──→ parent commit → END
      NEEDS_REVIEW  → brief → REVIEW ──DONE──→ parent commit → END
      ALREADY_SHIPPED → brief → REVIEW(closeout) ──DONE──→ parent commit → END
      STOP_BRANCH_DRIFT → END
  REVIEW MECHANICAL (one round) → parent applies the named edits, Phase stays REVIEW → new REVIEW
  REVIEW REVISE (≤3 behaviour misses) → BUILD → set Phase REVIEW → REVIEW
  REVIEW BLOCKED → parent writes ## Blocked → stop (checkbox stays `- [ ]`, brief stays)
```

- **MECHANICAL:** apply only the edits the finding names. Do not refactor further. Set Mechanical to `yes`. Re-run the task gates. Gates red → do not launch the reviewer. Increment **Retries**, write the gate failure to **Notes**, set Phase `BUILD`, run the build pass, then set Phase `REVIEW`. Gates green → leave Phase `REVIEW` and launch a new reviewer. One mechanical round per task. A second mechanical finding is a behaviour miss: write the finding to **Notes**, increment **Retries**, set Phase `BUILD`, run the build pass, then set Phase `REVIEW`. `closeout` has no mechanical round.
- **REVIEW REVISE:** increment **Retries**, set Phase `BUILD`, write the findings to **Notes**. Run the build pass. When it returns, set Phase `REVIEW`, then launch a new reviewer. Do not launch the reviewer while Phase is `BUILD`. Max **3 behaviour misses per task**. In `closeout` mode a behaviour miss is **not** retried — report findings and stop.
- **REVIEW BLOCKED:** write `## Blocked` from the return (**Retries**, **Tried**, **Failed because**, **Files**, **Human action**). Keep `## Task brief`. Delete `## In progress`. The session stops. Do not revert changes. Do not start the next task.
- **After DONE:** follow [phase-3-review.md](./phase-3-review.md) § Parent commit, then stop. Next is `/feature-check` for that task. Do not pick another task in this session. Follow **One task, then the check** in [_task-loop-common.md](./_task-loop-common.md).

## Runner rules
- This session reconciles, writes the brief, builds, applies one mechanical round, and commits. The reviewer does not edit and does not commit.
- Do not skip review after the build pass. `STOP_BRANCH_DRIFT` ends the session.
- Do not open a browser. Do not write a screen script. Do not start `/feature-check` in this session.
- Do not amend or push.
- **Human look** stays in `## Completed` and the commit body. The closing summary does not print it. The list a person acts on is `/feature-check`. Do not add whether the change fits the architecture. `## Code fit` in the tasks file is the locked fit. Do not redraw it.

## Blocking checks (stop before the build pass)
1. Preflight failed → report per `_registry-contract.md`.
2. A checked task has no `saved` or `human` line, and there is no resumable `## In progress` → stop. Next is `/feature-check`.
3. No unchecked task, and every task is `saved` or `human` → stop. Next is `/run-e2e`.
4. Current task listed under `## Blocked` → stop.
5. Prior tasks in run order not `- [x]` → stop (ordering violation).
6. Verdict `STOP_BRANCH_DRIFT` → stop.

## Output

Closing reply is the **Run summary** in `.cursor/prompts/_registry-contract.md`, after the session finishes. One summary covers the task this session finished, then the stop if there was one.

**Wrote** — for each finished task: `{taskId}` and the commit SHA. Do not print **Shipped**, **Review focus**, or **Human look**. Those stay in `## Completed`. Do not redraw `## Code fit`.

**Assumed** — mode inferences, unrelated dirty paths left unstaged, and any Review focus item.

**Next** — `/feature-check` for the task this session checked. When this session did not check a task because that check is still open, `/feature-check`. When every task is `saved` or `human`, `/run-e2e`. On a stop, the question or the reason instead:

- `STOP_BRANCH_DRIFT`, this task's files dirty: `{taskId}` is stopped. Its uncommitted files are on `{current}`, and the task branch is `{branch}`.
- `STOP_BRANCH_DRIFT`, work on another branch: `{taskId}` is stopped. This work is on `{other}`, not on `{branch}`.
- BLOCKED: `{taskId}` is stopped. The changes are still uncommitted. See `## Blocked`. The brief is still in the tasks file. The checkbox is open.
- Closeout found a behaviour miss: `{taskId}` is stopped. The checkbox is open. Then the findings.
- Already under `## Blocked`: `{taskId}` is stopped. `## Blocked` has to be cleared first.
- Ordering: `{taskId}` is stopped. Earlier tasks in the list are still open.
- No task left, and a checked task has no `saved` or `human` line: next is `/feature-check`.
- No task left, and every task is `saved` or `human`: next is `/run-e2e`.
```
