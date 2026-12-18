# Run the suite and verify the ticket (Phase 6)

Execute `.cursor/prompts/phase-6-e2e.md` for **one feature** after all DAG tasks are `- [x]` and `/feature-check` has a `saved` or `human` line for every task.

**Attach:** spec path + tasks path (e.g. `docs/screens/{role}/A-01b-example.md` and `docs/tasks/{role}/A01b-tasks.md`).

0. **Preflight** — per `.cursor/prompts/_registry-contract.md`: core registry files, Stack config incl. `e2e_test` and `e2e_dir`, topic `testing`, spec + tasks. Anything missing → **stop and report**. Next for E2E gaps: `/wire-e2e-preflight` in the product repo (not this command).
1. Read `docs/context-registry/index.md` → `workflow.md` → the `testing` topic file, then `.cursor/prompts/phase-6-e2e.md` (fenced block) and `_task-loop-common.md`.
2. Confirm phase-6 preconditions (all tasks `- [x]`, no `## In progress`, and every task is `saved` or `human` in `## Feature check`). A missing line stops for `/feature-check`. A `recheck` line stops for `/feature-check` for that task id. A `fail` line on an open checkbox stops for `/run-task`. A `fail` line still on a checked task stops for `/feature-check`. Do not write, edit, or delete a test. Do not rewrite a file listed as `saved`.
3. Last feature-check commit is the first `git log` subject on `**Branch:**` containing `feature check`. If none, write `rebase check not run — no feature-check commit` as a **Notes:** line in `## Verification` and continue. If `git reflog` shows a newer `rebase`, grep removed names, fix product-code hits (not tests), and re-run affected gates first (`unit_test` then `typecheck`). Do not stop for `/feature-check`. Missing reflog is not a rebase.
4. Run the diff-derived test subset, then `e2e_test` for the app, then the regression gate when this feature's commits touch fixtures, the data-access spine, or shared ids. Reconcile `## E2E deferrals` (no silent drops). Write `## Verification` (requirement trace, legacy parity, what ran and what did not). Propose `## Registry updates`; write only entries the person in this session accepts.
5. Record `## E2E done` only when both suite gates passed. Commit the tasks file (and accepted registry files) when the gates passed (see phase-6). A red `saved` file becomes a `recheck` line and is committed only when every red file maps to a `saved` (or journey) line. A red file with no `saved` line on this ticket: write Verification, do not write `recheck`, commit nothing; Next is a paste for a new chat to **correct** that file (delete only after the person approves a dropped requirement — see phase-6). Do not edit or delete that file in this session. Green Next is review `## Human verify`.

Do not launch subagents. Do not start new DAG tasks.

Stop after Verification and the registry ask are recorded.
