# Run the suite (Phase 6)

Execute `.cursor/prompts/phase-6-e2e.md` for **one feature** after all DAG tasks are `- [x]` and `/feature-check` has a `saved` or `human` line for every task.

**Attach:** spec path + tasks path (e.g. `docs/screens/{role}/A-01b-example.md` and `docs/tasks/{role}/A01b-tasks.md`).

0. **Preflight** — per `.cursor/prompts/_registry-contract.md`: core registry files, Stack config incl. `e2e_test` and `e2e_dir`, topic `testing`, spec + tasks. Anything missing → **stop and report**.
1. Read `docs/context-registry/index.md` → `workflow.md` → the `testing` topic file, then `.cursor/prompts/phase-6-e2e.md` (fenced block) and `_task-loop-common.md`.
2. Confirm phase-6 preconditions (all tasks `- [x]`, no `## In progress`, and every task is `saved` or `human` in `## Feature check`). A missing line stops for `/feature-check`. A `recheck` line stops for `/feature-check` for that task id. A `fail` line on an open checkbox stops for `/run-task`. A `fail` line still on a checked task stops for `/feature-check`. Do not write a test. Do not rewrite a file listed as `saved`.
3. Run `e2e_test` for the app. Run the regression gate when this feature's commits touch fixtures, the data-access spine, or shared ids. Record `## E2E done` only when both passed.
4. Commit the tasks file when the gates passed (see phase-6). A red `saved` file becomes a `recheck` line for that task id and is committed. Any other red file commits nothing.

Do not launch subagents. Do not re-run each task's meta `tests` files. Do not start new DAG tasks.

Stop after the gates are reported.
