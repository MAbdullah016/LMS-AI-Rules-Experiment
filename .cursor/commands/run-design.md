# Run design

Execute `.cursor/prompts/phase-1-design.md` for **one** screen spec that already has requirements and a split decision.

**Attach:** spec path (e.g. `docs/screens/{role}/A-01b-example.md`, or a piece spec). Derive screen ref from Metadata.

0. **Preflight** — per `.cursor/prompts/_registry-contract.md`: core registry files, `docs/screens/_template.md`, `docs/screens/INDEX.md`, the target spec, topics `data-layer` / `shared-types` when the spec touches them. Anything missing → **stop and report**; write nothing.
1. Read `docs/context-registry/index.md` → Phase 1 read order, then `.cursor/prompts/_phase-1-shared.md`, then `.cursor/prompts/phase-1-design.md` (fenced block).
2. `## Requirements` missing → stop; `/run-requirements` first. `## Split` missing, or its status is `Proposed` or `Creating` → stop; `/run-split` first. A parent with `Status: Created` → stop; design the first piece. A contract that cannot be named is an open question. Stop without writing `## Code shape`. A contract with no backend in this repo gets `Checked: no prior backend; consumer is {name}`, and Code shape is still written.
3. Write Summary, Layout, Code shape, Navigation, and API contracts. Mock data only when that screen has fixtures or an example. Keep Requirements, Legacy behaviour, States, and Split. On a piece, Legacy behaviour and States stay on the parent; read them there.
4. Run `python3 .cursor/skills/ears-consistency/scripts/ears_lint.py` on that spec after `## Code shape` is on the file. Fix every error. List every warning in the run summary and finish. A warning does not block.

Do not write product code. Do not read downstream specs. Do not edit `## Requirements`, `## Legacy behaviour`, `## States`, or `## Split`.

When the lint is clean, the next command is `/run-decompose` on this spec.
