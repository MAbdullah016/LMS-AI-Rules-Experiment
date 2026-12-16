# Registry maintenance

Project memory lives here — not in chat. Update on every behavior/structure change without waiting for a user prompt.

## During DAG tasks

- **REVIEW DONE** on a task → append **In code** bullets to the relevant Rules file or a project-context section (create scoped context file when a package/app first ships substantive work).
- New domain terms → `terminology.md`.
- New entities or API contracts → `data-model.md`.
- Repeat review findings on the same pattern → amend the matching **Rules** file.

## When a screen ships

Last task on a screen: consolidate touched registry files into current-state prose (no changelog). Split any file **>250 lines** if you touch it.

## Scratch

- `docs/context-registry/tmp/` only — gitignored.
- Promote validated facts before ending session; delete scratch when merged.

## Amend Rules, not one-off chat

Normative conventions belong in **Rules** under this folder (`frontend.md`, `testing.md`, …), not duplicate `.cursor/rules` topic files.

## Phase 1 backfill

When Phase 1 prompts discover missing registry facts for a package, grep/read code, append using the template in `.cursor/prompts/_phase-1-shared.md`, and note confidence in the run summary.