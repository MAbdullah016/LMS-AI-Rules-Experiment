# Bootstrap — monorepo + agent workflow (no product spec)

One-time scaffold for a **new repo** (or pre-ingest repo). Invoked by pasting this prompt (no Cursor command required). **Do not** ingest functional specs or create screen inventory here. **Do not** re-run after ingest — ingest and implementation extend docs and code later without repeating bootstrap.

**Shared workflow:** commands, skills, rules, and phase prompts live in the [ai-rules](https://github.com/khobabc/ai-rules) repo (`dotcursor/`). Product repos add the `ai-rules` **git submodule** (branch `main`) and link `.cursor` → `ai-rules/dotcursor` (see `ai-rules/scripts/link-cursor.sh`). Do **not** fork or copy that tree into the product repo.

**Process reference:** an existing product repo defines **registry shape** and **delivery layout** — read for behavior, not to paste screen inventory, EARS, tasks, or registry **In code** facts.

| Ask user if missing | Example |
|---------------------|---------|
| Repo state | empty / existing (tree summary) |
| Package scope | `@acme` |
| Product name | docs only |
| Test / typecheck / E2E commands | per stack — become Stack config |
| Primary datastore / API stack | per constraints (Prisma + Hono, KMP backend, etc.) |
| Existing docs to honor | user-listed paths only (see prompt § Discovery) |
| ai-rules remote | `https://github.com/khobabc/ai-rules.git` submodule at `ai-rules/` |

---

## Prompt

```
# Bootstrap — monorepo + agent workflow

## Role
Scaffold monorepo tooling, backend skeleton (when applicable), and **product-specific agent docs** (`docs/context-registry/`, delivery stubs, `AGENTS.md`). Wire the shared Cursor bundle from **ai-rules**. No product screens, no functional spec inventory, no role-specific apps until later phases.

Wire defaults to **product and stack reality** from **user-confirmed** inputs — so the skeleton does not fight later Phase 0–2 work.

## Discovery (interactive — before reading widely)
Do **not** assume fixed paths under `docs/` or the repo root. Ask the user explicitly:

| Question | Purpose |
|----------|---------|
| What documents matter for **stack and product**? | Paths, URLs, or paste (spec, ADR, README, prior architecture). |
| What documents matter for **delivery workflow** (if any already exist)? | e.g. own `AGENTS.md`, partial registry — or "none, greenfield registry". |
| Is `docs/` (or similar) already populated? | If yes: list top-level entries; ask which are **in scope for bootstrap** vs leave untouched until Phase 0+. |
| Optional: path to a **reference product repo**? | Read only to learn registry **shape** and monorepo floor — not to copy screens/tasks verbatim. |

**Read only** what the user listed or confirmed after you show a short inventory of obvious candidates (e.g. root manifests, `docs/` tree). If the user says "skip docs", do not ingest existing screen specs, tasks, or product drafts into scaffold decisions.

### Existing `docs/` (when present)
Bootstrap scope is **workflow + minimal monorepo**, not reconciling full product documentation.

- **In scope to read** (only if user confirms): files they name for stack/constraints; empty or stub workflow dirs you will extend.
- **Out of scope unless user explicitly includes:** `docs/screens/**` (canonical specs), `docs/tasks/**`, `docs/product/spec-map.md`, draft inventories — do not treat these as authority for what to build during bootstrap; do not merge them into registry **In code**.
- **Preserve, do not overwrite:** confirmed out-of-scope files — extend adjacent workflow files only; if a path conflict exists, stop and ask.

Record chosen inputs and "ignored for bootstrap" paths in the plan (later: `docs/product/constraints.md` § Sources).

## Product and stack alignment (before GO)
From **confirmed** attachments and reads only:

1. **Extract** — roles/portals (names only), auth model, primary datastore, API style, mock-first vs API-first, deployment shape, existing code constraints.
2. **Write `docs/product/constraints.md`** — **Must match** bullets for scaffold-affecting choices; **Sources** table (path | used for bootstrap? yes/no). Resolve conflicts between defaults and spec in the plan before GO.
3. **Write `docs/product/roles-and-packages.md`** — tentative role → `ui-*` / `*-frontend` `(tentative)`; no package creation until a screen's requirements are written, or BUILD.
4. **Registry (docs only)** — set `summary.md` one-liner + scope prefix; `terminology.md` for domain terms from confirmed material only. No **In code** sections.
5. **Scaffold deltas** — adjust minimal monorepo floor per `constraints.md` (e.g. omit `apps/api` only when documented and user-confirmed).

If the user provided no product material, use the ask-user table defaults and note in `constraints.md`: bootstrap defaults — confirm at Phase 0 ingest.

## Monorepo (minimal — count of consumer apps unknown)
Create only what every product needs before any screen has requirements (honor `docs/product/constraints.md`):

- pnpm workspaces, TypeScript, Node engines, root test script pattern (ask lint / format if unclear)
- `packages/shared-types`, `packages/api-client`, `packages/mock-data`, `packages/database` (Prisma stub + client export when applicable; datasource per constraints)
- Backend app(s) per constraints (e.g. `apps/api` Hono stub, or KMP/shared core) — omit only when documented and user-confirmed
- `apps/e2e` (Playwright stub)

**Do not** create `packages/ui-*` or role-specific frontends here.

Boundaries (author into registry **Rules**): UI packages import `api-client` only; not `mock-data`. Apps wire mock vs real. Same **substance** as a mature reference `data-layer.md` / `frontend.md`, written for this repo.

## Agent workflow — shared vs product-local

### Shared (ai-rules — do not author in the product repo)
1. Add submodule: `git submodule add -b main https://github.com/khobabc/ai-rules.git ai-rules`
2. Link Cursor: `ai-rules/scripts/link-cursor.sh` from the product repo root → `.cursor` → `ai-rules/dotcursor`
3. Commit `.gitmodules`, submodule pointer, and document `git submodule update --init --remote ai-rules` for teammates.

The bundle includes `.cursor/commands`, `.cursor/skills`, `.cursor/rules`, and `.cursor/prompts/` (phase 0–6, bootstrap meta-doc, `_task-loop-common`).

### Product-local (author in the target repo)
- `AGENTS.md` → `docs/context-registry/index.md` (brief; see ai-rules `examples/AGENTS.snippet.md`)
- **Context registry** — Core + Rules only at bootstrap: `index.md`, `registry-map.md`, `maintenance.md`, `workflow.md`, `summary.md`, `terminology.md`, plus Rules files (`data-layer`, `data-model`, `shared-types`, `frontend`, `testing`, `database`, `backend`, `auth`, …). Empty **In code** where greenfield.
  - **Project context** files: create **only** when matching packages/apps are created later (`maintenance.md` § new package).
  - `tmp/.gitkeep` + gitignore scratch under `docs/context-registry/tmp/`.
- In `workflow.md`, reference prompts as `.cursor/prompts/…` (not `docs/prompts/`).
- **`workflow.md` § Stack config (required)** — author every key in `.cursor/prompts/_registry-contract.md` § Stack config from the confirmed stack (`scope`, `unit_test`, `typecheck`, `app_test`, `e2e_test`, `e2e_dir`, `scenario_test`, `modes`, `layers`, optional `thin_host_shell`). `/run-decompose`, `/run-task`, `/feature-check`, and `/run-e2e` stop and report when a key they require is missing. The `testing` topic names the saved screen-script shape. An API test mirrors an existing test in that package. `/feature-check` deletes injected-failure probes after they run. Also author a Rules file for each **topic** the contract lists that applies to this stack (`testing`, `data-layer`, `shared-types`, `data-model`, `frontend`), and map them in `registry-map.md`.
- **Delivery docs:** `docs/screens/_template.md` (pruned shape: Metadata, Legacy behaviour, States, Summary, Layout, Code shape, Requirements, Navigation, API contracts; Mock data only when that screen has fixtures or an example. Code shape names packages and contract members, not source paths or method bodies. No `## Fit`, no EARS category headings), `docs/screens/INDEX.md` (empty inventory rules), empty `docs/tasks/`.
- `docs/product/` — at minimum `constraints.md` + `roles-and-packages.md` from alignment; Phase 0 adds drafts + traceability later.

## Registry maintenance (same substance as reference `maintenance.md` + `workflow.md`)
Seed; REVIEW DONE same-commit scope; `Shipped:` / `Review focus:` / `Human look:`; consolidate; split; Phase 1 backfill rules; amend **Rules** on repeat REVIEW issues.

## This session must NOT
- Run full Phase 0 ingest (screen drafts) unless user explicitly expands scope
- Run Phase 1–6 on a screen
- Create role-specific `ui-*` / `*-frontend` packages or apps
- Import reference screen list, tasks, or fabricated APIs
- Copy or edit files inside `ai-rules/` unless the user explicitly asked to change the shared module
- Treat all of `docs/` as bootstrap authority without user confirmation

## Process
1. Discovery Q&A; inventory repo; list gaps vs deliverables
2. Ask missing inputs; confirm which existing paths are in scope
3. Present plan (`constraints.md` summary, scaffold deltas, shared link vs files to **author**) → stop for **GO**
4. On GO: submodule + link `.cursor`; scaffold code + **author** product docs/registry
5. Handoff: user runs `/run-ingest-spec` or Phase 0 prompt with functional spec (+ optional doc list)
```
