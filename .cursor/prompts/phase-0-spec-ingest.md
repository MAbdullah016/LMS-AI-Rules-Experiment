# Phase 0 — Ingest functional spec → rough screen drafts

Reusable prompt for any product. Invoked via `/run-ingest-spec` or by pasting this prompt with the spec attached. **Docs only** — no new packages, apps, or product code. **Do not** re-run bootstrap (`bootstrap-monorepo-and-agent-workflow.md`).

| Placeholder | Example |
|-------------|---------|
| `{{FUNCTIONAL_SPEC}}` | file path and/or pasted body |
| `{{SPEC_FORMAT}}` | html \| md \| text (infer if omitted) |
| `{{STACK_DOCS}}` | optional — ask user for paths/paste if omitted; must not contradict in drafts |
| `{{EXISTING_DOC_PATHS}}` | optional — which existing repo docs to read (default: ask; do not read all of `docs/`) |

Downstream: `/run-requirements` → `/run-split` → `/run-design` → Phase 2 `/run-decompose` → `/run-task` (build, then a fresh reviewer) → `/feature-check` → `/run-e2e`. **App / package** per screen is chosen when requirements are written and at decomposition, not here.

---

## Prompt

```
# Phase 0 — Ingest functional spec

## Role
Turn functional/product spec into rough per-screen drafts, build order, and light traceability. Record **tentative** roles and package mapping under `docs/product/` only — confirm when requirements are written / first BUILD.

Do not write product code. Do not create `packages/*` or `apps/*`. Do not run Phase 1–6. Do not append registry **In code**.

## User input
- Functional spec: {{FUNCTIONAL_SPEC}} (HTML, Markdown, or plain text)
- Optional: {{STACK_DOCS}} — architecture, contracts, or stack notes
- Optional: {{EXISTING_DOC_PATHS}} — if omitted, **ask** which existing files matter; do not ingest the whole `docs/` tree by default

## Preflight
Follow `.cursor/prompts/_registry-contract.md` for `/run-ingest-spec`: core registry files (`docs/context-registry/` — created by the bootstrap prompt), `docs/screens/_template.md`, `docs/screens/INDEX.md`. Anything missing → **stop and report** (suggest the bootstrap prompt); write nothing.

## Discovery (interactive)
1. List obvious workflow anchors (`docs/context-registry/index.md`, `docs/screens/INDEX.md`, `docs/product/constraints.md` if present).
2. Ask user which paths to read for ingest (add to **Sources** in `constraints.md`). **Default ignore** unless user includes: canonical `docs/screens/{role}/*.md`, `docs/tasks/**`, registry **In code** sections (read for drift only if user asks).
3. **Spoken checklist — ask every time, out loud. Do not infer "None."** Record every answer, including "None", on each draft under **Context** (below). A skipped question and a "None" answer must be distinguishable later.
   - Design files, or a design-canvas directory?
   - A running/live reference (preview URL, a reachable deployed instance)?
   - Current server/environment URL(s) for this spec?
   - Related tickets or docs not already in the functional spec?
   - Does this replace, port, or extend an existing screen or flow? Which one — the file, or where in the running app it is reached?
   - Anything else worth attaching (a thread, a screenshot, a prior similar screen)?
4. Read confirmed paths + functional spec only.

## Read first (workflow — always)
1. `docs/context-registry/index.md` → `workflow.md`, `summary.md`, `terminology.md`
2. `docs/screens/_template.md` (canonical shape **after** Phase 1, including `## Code shape` — packages and contracts, no source paths or method bodies — drafts stay lighter and do not include Summary or Code shape)
3. `docs/screens/INDEX.md`
4. User-confirmed product files (often `docs/product/roles-and-packages.md`, `docs/product/constraints.md` from bootstrap) — update; do not fight documented stack choices

## Align with product + stack (documentation only)
- Extract personas, auth model, data stores, and deployment assumptions from spec + {{STACK_DOCS}}.
- Create or update `docs/product/constraints.md`: bullets for **must match** decisions (e.g. datasource, auth provider, mock-first vs API-first, monorepo boundaries). Flag conflicts with the standard layer spine (`shared-types` → `api-client` → `ui-*` → apps; see `_registry-contract.md` § Layer roles) in **Open questions** on affected drafts.
- Create or update `docs/product/roles-and-packages.md`: table **Role** | **Tentative packages/apps** | **Notes** `(tentative)` where speculative — no filesystem scaffold.
- Update `docs/context-registry/terminology.md` only for domain terms introduced by the spec (not implementation).
- Touch `summary.md` only for neutral product name / one-line scope if bootstrap left a placeholder — no shipped-feature **In code** prose.

## Rough draft (`docs/screens/drafts/{role}/{Ref}-{slug}-draft.md`)
Keep concise (agent-readable, not exhaustive):

| Section | Content |
|---------|---------|
| Metadata | Ref, Name, Role, Type, Route (TBD ok), Build order #, link to functional spec section/anchor |
| Context | spoken-checklist answers, each including "None" when that was the answer |
| User goal | 3–5 bullets |
| Layout | ASCII sketch |
| States | happy path + key edges (names only) |
| Legacy behaviour | inventory below, or one None line |
| Open questions | blocking vs non-blocking; cite `constraints.md` conflicts |
| API sketch | resource names only — no repo module paths |
| Deps | screens that must exist first (for INDEX order) |

No full EARS, no HTTP tables, no component paths.

## Legacy behaviour
When the draft replaces or extends a screen that already exists, read that code and write a numbered table on the draft. Columns: `#` | Area | Legacy does | Evidence (`file:line`). Scan the whole old screen, including behaviour the spec never names:

- every field, control, and its default
- what enables, disables, or hides each one
- every request the old code sends, and every parameter on it
- permission checks
- what it saves, and any saved format another reader depends on
- every entry point
- failure behaviour

A spec that says the behaviour stays as it is today still gets this table. When a row's code cannot be cited, the Evidence cell is `unresolved — {what you looked for}`. Do not invent a line. That cell does not stop the draft. When nothing is replaced, the section is one line: `None — new behaviour, nothing to match.`

## INDEX.md
Add/update rows: Ref, Name, Type, Route, Doc → draft path, Build order # with short rationale (nav, data, auth, parent→child).

## Traceability
`docs/product/spec-map.md`: functional section or ID → screen Ref (table only).

## Requirements handoff (later — not this session unless the user says to continue)
- `/run-requirements` writes canonical `docs/screens/{role}/{Ref}-….md` per `_template.md` (legacy inventory, states, requirements). `/run-split` then `/run-design` finish that file.
- **Keep** draft files (history); canonical is authority after requirements are written

## Stop if
Blocking open questions prevent defensible build order — list them; do not invent screens to fill gaps.

## Must NOT
- Create or modify `packages/*`, `apps/*`, Prisma models, or routes
- Append registry **In code**
- Write `docs/tasks/**` task DAG (Phase 2)
- Re-run bootstrap monorepo prompt
```
