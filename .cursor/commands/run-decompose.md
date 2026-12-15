# Run task decomposition (Phase 2)

Execute `.cursor/prompts/phase-2-task-decomposition.md` for **one** pruned screen spec.

**Attach:** spec path (e.g. `docs/screens/{role}/A-01b-example.md`). Optional: tasks path (e.g. `docs/tasks/{role}/A01b-tasks.md`) — omit to derive from spec Metadata.

0. **Preflight** — per `.cursor/prompts/_registry-contract.md`: core registry files, Stack config, topic `data-model` when the spec adds or changes persisted storage or fixtures, topic files for the spec's packages, a pruned spec with `## Requirements` and `## Code shape`. Anything missing → **stop and report**; write nothing. A missing `data-model` file when the spec stores nothing new is a note, not a stop. An `## Open Questions` bullet other than `- None.` without `**Answered:**` → stop; `/run-requirements` first. `## Open Questions` itself is not a leftover heading.
1. Read `docs/context-registry/index.md` → Phase 2 read order, then `.cursor/prompts/phase-2-task-decomposition.md` (fenced block).
2. When the spec adds or changes persisted storage or fixtures, read the `data-model` topic file and extend the entity map or fixture graph only for that delta (per `maintenance`). No new storage and no file → note it and continue.
3. Follow the prompt: blocking checks, then data model delta + pattern match + layer inventory + ordered slices.
4. When Layout frames use state names from `## States` and cite requirements that exist, write `**Design final:** {Ref} matches the requirements` and continue. Ask only when a frame is unjustified, a required visible state has no frame, or Layout contradicts `## Summary`. A layout that is one line, with no visible states, records `**Design final:** no layout` and does not ask.
5. Write `docs/tasks/{role}/{RefKey}-tasks.md` in the same turn when blocking checks pass, `**Design final:**` is recorded, and no **Fit decision** applies (registry `workflow` topic: Phase 2 tasks file). The file includes `## Code fit` (one diagram) before `## Tasks`.

Do not write product code. Do not rewrite the spec. Do not redraw spec `## Code shape`.

Stop without writing the tasks file on blocking checks, a fit decision (new package, the second caller adding a shared transport or wire-parse module that does not exist yet, a second model, an extract/parallel orchestration flow, or `## Summary` / `## Code shape` contradicted by parent data), a layout that contradicts the requirements, a split that is still open, or explicit analysis-only / REVISE. The first caller keeps that code inline, and the tasks file is still written ([LAYERING.md](../../docs/LAYERING.md) § Second caller). After a code-shape answer (new package, transport, or which model), write the tasks file in that turn once `**Design final:**` is recorded. If the answer changes what the spec stores or reads, do not write tasks and do not edit the spec — re-run `/run-requirements`. If `## Summary` or `## Code shape` itself is wrong, re-run `/run-design`.
