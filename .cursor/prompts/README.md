# Agent prompts

Repo-agnostic phase prompts for the task-bound pipeline. Consumed via **`.cursor/prompts/`** (this folder inside the [ai-rules](https://github.com/khobabc/ai-rules) `dotcursor` bundle).

**Nothing product-specific lives here.** Conventions come from the product's `docs/context-registry/`; commands and layer mapping come from its **Stack config**. If either is missing, the agent **stops and reports** — see [_registry-contract.md](./_registry-contract.md).

Package imports written as `@{scope}/…` mean the workspace scope from Stack config `scope`.

| Phase | Prompt | Purpose |
|-------|--------|---------|
| — | [bootstrap-monorepo-and-agent-workflow.md](./bootstrap-monorepo-and-agent-workflow.md) | One-time greenfield scaffold (paste prompt; no command) |
| 0 | [phase-0-spec-ingest.md](./phase-0-spec-ingest.md) | Functional spec → drafts, INDEX, `docs/product/*` traceability (docs only) |
| 1 | [phase-1-requirements.md](./phase-1-requirements.md) | Drift check, legacy inventory, state table, EARS requirements |
| 1 | [phase-1-split.md](./phase-1-split.md) | Confirm the spec is one shippable behaviour, or write one requirements spec per piece |
| 1 | [phase-1-design.md](./phase-1-design.md) | Summary, Layout, Code shape, backend check on each contract |
| 2 | [phase-2-task-decomposition.md](./phase-2-task-decomposition.md) | Code-fit diagram plus ordered checkbox task list — inferred gates; mode per package |
| **3–5** | **[phase-3-5-orchestrator.md](./phase-3-5-orchestrator.md)** | **Run one task via `/run-task`** — reconcile + brief + build in this session, fresh reviewer, then stop. Next is `/feature-check`. The build does not write a screen script |
| BUILD | [phase-3-build.md](./phase-3-build.md) | Tests + impl in this session; `tdd` behavioural tasks are test-first via a fresh subagent. No screen script |
| REVIEW | [phase-3-review.md](./phase-3-review.md) | Fresh reviewer. Gates once. Names a mechanical edit. Does not edit or commit. Behaviour REVISE / BLOCKED |
| — | [../skills/feature-check/SKILL.md](../skills/feature-check/SKILL.md) | **`/feature-check`** grades the last checked task against the spec. Derives a complete scenario list from that task's commit first. A test that needs no product-code change is kept. Injected failures are throwaway. Then `/run-task`, until every task is `saved` or `human` |
| — | [../skills/wire-e2e-preflight/SKILL.md](../skills/wire-e2e-preflight/SKILL.md) | **`/wire-e2e-preflight`** authors product E2E keys and the E2E package so `/feature-check` and `/run-e2e` pass preflight. Does not grade tasks |
| 6 | [phase-6-e2e.md](./phase-6-e2e.md) | Suite + ticket check after `/feature-check`. Requirement trace, deferrals, registry proposals. Does not write a test or a second human list |

Shared files (included, not run): [_registry-contract.md](./_registry-contract.md) (preflight, Stack config, layer roles, topics, **logging** → registry `observability` then [OBSERVABILITY.md](../../docs/OBSERVABILITY.md)) · [_phase-1-shared.md](./_phase-1-shared.md) (registry backfill and the screen template skeleton for requirements and design) · [_task-loop-common.md](./_task-loop-common.md) (pick / resume / order, tasks-file sections) · [_thin-host-shell.md](./_thin-host-shell.md) (opt-in, `thin_host_shell: yes`).

### Run requirements (Phase 1)

**Command:** `/run-requirements` — attach `{{TARGET_SPEC_PATH}}` (derive `{{TARGET_SPEC_REF}}` from Metadata).

Analysis first; stop on unresolved open questions (`Needs proof:` must be answered by a run). Writes the legacy inventory, the state table, Open Questions, and requirements, then a fresh-agent challenge pass. Does not write the design. Next is `/run-split` only when every Open Questions bullet is `- None.` or has `**Answered:**`. See [phase-1-requirements.md](./phase-1-requirements.md).

### Run split (Phase 1)

**Command:** `/run-split` — attach `{{TARGET_SPEC_PATH}}`.

After requirements, before design. Judges whether the spec is one shippable behaviour. One coherent behaviour is recorded as `Not split` in that turn. A real split asks in this session, then writes one requirements-only spec per piece and does not design the parent. See [phase-1-split.md](./phase-1-split.md).

### Run design (Phase 1)

**Command:** `/run-design` — attach `{{TARGET_SPEC_PATH}}`.

Requires a recorded split decision (`Not split`, or a piece). Writes Summary, Layout, Code shape, and a backend `Checked:` line on each contract. Fresh-agent challenge pass; lint only if that pass did not stop. Errors are fixed. Warnings are listed and do not block. See [phase-1-design.md](./phase-1-design.md).

### Run spec ingest (Phase 0)

**Command:** `/run-ingest-spec` — attach functional spec; optional stack doc paths.

Docs only — drafts (spoken checklist as Context, legacy-behaviour inventory), INDEX, `docs/product/`. See [phase-0-spec-ingest.md](./phase-0-spec-ingest.md).

### Run decomposition (Phase 2)

**Command:** `/run-decompose` — attach `{{SPEC_PATH}}`; optional `{{TASKS_PATH}}`.

Extend-first audit, layer inventory, ordered slices. A layout that matches its requirements records `**Design final:**` and the tasks file is written. Ask when a frame is unjustified, a required visible state has no frame, or Layout contradicts `## Summary`. Write the tasks file with `## Code fit` when blocking checks pass, that line is recorded, and no fit decision is open (no GO). See [phase-2-task-decomposition.md](./phase-2-task-decomposition.md).

### Run a task (Phases 3–5)

**Command:** `/run-task` — attach `{{SPEC_PATH}}` + `{{TASKS_PATH}}`. `closeout` is accepted and is not required.

On a **fresh pick** the runner reconciles the task against the branch **and the working tree**, then builds in this session. On **resume** (`## In progress` present) it skips reconciliation. A fresh reviewer judges the diff and does not edit it. This session commits and flips the checkbox on DONE. An already-shipped task is closed out in the same run. A `## Feature check` fail line for that task is not already shipped. The build does not write a screen script. After the commit, the session stops. A checked task with no `saved` or `human` line is not picked. The closing reply is the run summary: task id, commit, and the next command. Next is `/feature-check`. See [_task-loop-common.md](./_task-loop-common.md).

```
/run-task → preflight → pick / resume
  fresh pick → reconcile
      NEEDS_BUILD     → brief → build → set phase REVIEW → fresh review ──DONE──→ checkbox [x] → /feature-check
      NEEDS_REVIEW    → brief → fresh review ──DONE──→ checkbox [x] → /feature-check
      ALREADY_SHIPPED → brief → fresh review(closeout) → checkbox [x] → /feature-check
      feature-check fail → NEEDS_BUILD even when tests are green
      STOP_BRANCH_DRIFT → END (this task's files are dirty on the wrong branch)
  MECHANICAL (one round) → apply the named edit, phase stays REVIEW → fresh review
  behaviour REVISE (max 3 per task) → build → set phase REVIEW → fresh review
  BLOCKED: keep changes and the brief, append ## Blocked — checkbox stays [ ]
           human fixes + removes entry → re-run → NEEDS_REVIEW
```

The build prompt runs in this session. Review is a fresh subagent. The parent sets Phase to `REVIEW` after the build returns, then launches the reviewer.

### Feature check

**Skill:** `/feature-check` — attach `{{SPEC_PATH}}` + `{{TASKS_PATH}}` after `/run-task` checks a task. Open tasks may remain.

A fresh session reads the spec and the code. It derives a complete scenario list from that task's commit ([qa-scenarios.md](../skills/feature-check/qa-scenarios.md); Expected from the spec), then grades the last checked task. A screen task saves a script for the real flow, run with Stack config `scenario_test`. An API task saves a test for the real call, run with `unit_test`, and does not change product code. An injected network error, server error, or slow response is a throwaway probe, then deleted, and is not copied into the kept test. The expected result comes from the spec. A miss is a `fail` line, that task's checkbox is opened, and the app is not edited. The reply lists the cases a person must verify for this task, each with the reason the agent cannot be trusted and the file. When a task is still open, next is `/run-task`. When every task is `saved` or `human`, the journey script is written if a flow crosses tasks, and next is `/run-e2e`. On a fail, next is `/run-task`. See [../skills/feature-check/SKILL.md](../skills/feature-check/SKILL.md).

### Run E2E (Phase 6)

**Command:** `/run-e2e` — attach `{{SPEC_PATH}}` + `{{TASKS_PATH}}` when every task is `- [x]` and every task is `saved` or `human` in `## Feature check`. Missing `e2e_test` or `e2e_dir`: **`/wire-e2e-preflight`** first.

Runs the diff-derived test subset, Stack config `e2e_test`, and the regression gate when this feature touched fixtures, the data-access spine, or shared ids. Writes `## Verification` (requirement trace, legacy parity, E2E deferrals, what was not run) and `## Registry updates` (propose; write only what the person accepts). Does not write, edit, or delete a test. Does not rewrite a saved file. A red saved file becomes a `recheck` line (and is committed) only when every red file maps to a `saved` line; next is `/feature-check` for that task. A red file with no `saved` line on this ticket: no `recheck`, no commit; Next is a paste for a new chat to correct that file, then `/run-e2e` again (delete only after the person approves a dropped requirement). Gates passed: Next is review `## Human verify`. See [phase-6-e2e.md](./phase-6-e2e.md).

Optional per-repo ad-hoc UI prompts may live under `docs/`.
