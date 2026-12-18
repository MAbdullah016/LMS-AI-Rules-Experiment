# Run functional spec ingest (Phase 0)

**Runs Phase 0** using `.cursor/prompts/phase-0-spec-ingest.md` — creates/updates drafts, INDEX, `docs/product/*`.

Execute `.cursor/prompts/phase-0-spec-ingest.md`. **Docs only.**

**Attach:** functional spec (file path and/or pasted body). Optional: stack doc paths. If existing `docs/` is non-empty, list which paths to read — agent asks when unclear (does not ingest the whole tree).

0. **Preflight** — per `.cursor/prompts/_registry-contract.md`: core registry files, `docs/screens/_template.md`, `docs/screens/INDEX.md`. Anything missing → **stop and report** (suggest the bootstrap prompt); write nothing.
1. Read `docs/context-registry/index.md` → `workflow.md`, then `.cursor/prompts/phase-0-spec-ingest.md` (fenced block).
2. Ask the spoken checklist (design files, live reference, environments, related docs, replaces/extends, other) out loud every time. Record each answer, including "None", on the draft **Context**.
3. Create or update `docs/product/`, `docs/screens/drafts/` (including `## Legacy behaviour` and **Context**), and `INDEX.md` per the prompt.
4. Do not create `packages/*` or `apps/*`. Do not append registry **In code**. Do not re-run bootstrap.

If blocking open questions prevent build order, stop and list them.
