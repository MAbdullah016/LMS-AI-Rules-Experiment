# Run split

Execute `.cursor/prompts/phase-1-split.md` for **one** screen spec whose requirements are already written.

**Attach:** spec path (e.g. `docs/screens/{role}/A-01b-example.md`). Derive screen ref from Metadata.

0. **Preflight** — per `.cursor/prompts/_registry-contract.md`: core registry files, `docs/screens/_template.md`, `docs/screens/INDEX.md`, the target spec. Anything missing → **stop and report**; write nothing. `## Requirements` missing → stop; `/run-requirements` runs first. An `## Open Questions` bullet other than `- None.` without `**Answered:**` → stop; `/run-requirements` first.
1. Read `docs/context-registry/index.md` → Phase 1 read order, then `.cursor/prompts/phase-1-split.md` (fenced block).
2. Decide whether this spec is one shippable behaviour or several. A piece needs its own requirements, its own pass/fail, its own merge that leaves the default branch releasable, and enough size to be worth its own design.
3. When the spec is one coherent behaviour, write `Status: Not split` and the reason in this turn. Do not ask. When it is several pieces, write the proposal into `## Split` and ask in this session. Wait. Do not write piece specs until the user chooses that.
4. On a yes, write one requirements-only spec per piece, update `docs/screens/INDEX.md`, and mark the parent `Status: Created`. In each piece's `## Requirements`, copy every group summary along with that group's requirements. When a piece takes only some of a group's requirements, rewrite that group's summary to cover only those, and leave the requirements and the `Example:` lines unchanged. Do not write design sections. Do not create tracker issues.

Do not write product code. Do not lint.

`/run-design` does not run on this spec until `## Split` says `Not split`, or until it runs on a piece.
