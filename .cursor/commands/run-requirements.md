# Run requirements

Execute `.cursor/prompts/phase-1-requirements.md` for **one** screen spec.

**Attach:** spec path (e.g. `docs/screens/{role}/A-01b-example.md`). Derive screen ref from Metadata.

0. **Preflight** — per `.cursor/prompts/_registry-contract.md`: core registry files, `docs/screens/_template.md`, `docs/screens/INDEX.md`, the target spec. Anything missing → **stop and report**; write nothing.
1. Read `docs/context-registry/index.md` → Phase 1 read order, then `.cursor/prompts/_phase-1-shared.md`, then `.cursor/prompts/phase-1-requirements.md` (fenced block).
2. Reply with the **Run summary** in `.cursor/prompts/_registry-contract.md`. **Wrote** names the sections now on the spec. **Assumed** lists each product behavior this run chose, with its requirement ID, plus any `unresolved` legacy row. **Next** is `/run-split` on this spec when requirements are written. Put a sequence gap or a registry backfill in that summary. Do not add review tags or EARS category headings inside `## Requirements`.
3. Write `## Legacy behaviour`, `## States`, and — once every open question is answered — `## Requirements`. Stop. Do not write Summary, Layout, Code shape, Navigation, Mock data, or API contracts. Do not create `## Split`. If this run adds, removes, or moves a requirement ID, delete an existing `## Split` whose status is `Proposed` or `Not split`, and say `/run-split` must be run again. Rewording a requirement sentence leaves `## Split` in place.
4. A file with `Split from:` revises only its `## Requirements`. A parent whose `## Split` says `Status: Created` is not edited.

Do not write product code. Do not read downstream specs. Do not lint. Do not write design sections.

When requirements are on the file, the next command is `/run-split` on this spec.

Registry backfills may be written when facts are missing (see `context-registry/workflow.md`); do not document unbuilt work for the screen being specified.
