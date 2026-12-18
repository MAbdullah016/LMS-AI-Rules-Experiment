---
name: adopt-ai-rules
description: >-
  Adopt or update the shared ai-rules Cursor bundle in a product repo: git submodule
  on main, symlink .cursor to ai-rules/dotcursor, product-local ai-rules-sync/
  (git hooks + sync.sh), migrate off docs/prompts, fix context-registry references.
  Use when the user runs /adopt-ai-rules, asks to migrate/link ai-rules, adopt shared
  cursor rules, bump the ai-rules submodule, or wire a monorepo to the ai-rules repo.
  Accepts a product repo path; defaults to the workspace root when it is a product repo.
---

# Adopt or update ai-rules in a product repo

Canonical human doc: [docs/ADOPTION.md](https://github.com/khobabc/ai-rules/blob/main/docs/ADOPTION.md) (in the ai-rules repo). This skill is the agent procedure.

**Default remote:** `https://github.com/khobabc/ai-rules.git`  
**Submodule path:** `ai-rules/` (branch `main`)  
**Link:** `.cursor` → `ai-rules/dotcursor` via `ai-rules/scripts/link-cursor.sh`  
**Teammate sync (product repo):** `ai-rules-sync/` — see `examples/ai-rules-sync/` in ai-rules

## Inputs

| Input | Meaning |
|-------|---------|
| **Product repo path** | Absolute or relative path to the monorepo root (e.g. LMS, flux). If omitted, use workspace root when it contains `docs/context-registry` or `package.json` and is not the ai-rules repo itself. |
| **Mode** | `auto` (default): detect first-time vs update. `dry-run`: report only, no writes. `first-time`: force full migration. `update`: bump submodule + relink only. |

If the workspace **is** the ai-rules repo, require an explicit product repo path.

## 0. Detect state (read-only)

From **product repo root**, record:

| Check | First-time / migrate signal | Already adopted signal |
|-------|----------------------------|-------------------------|
| `ai-rules/.git` or `ai-rules` in `.gitmodules` | missing → need submodule | present |
| `.cursor` | regular **directory** → replace with symlink | **symlink** to `ai-rules/dotcursor` |
| `ai-rules-sync/sync.sh` | missing → run install step | present (committed) |
| `docs/prompts/` | exists → remove after link (prompts live in bundle) | should be absent |
| `docs/context-registry/workflow.md` | contains `docs/prompts` or `/run-sync-bootstrap-prompts` | uses `.cursor/prompts`, no sync command |
| **Registry readiness** (`.cursor/prompts/_registry-contract.md`) | core files missing, or `workflow.md` has no `## Stack config` with the required keys | all present — `/run-decompose`, `/run-task`, `/feature-check`, `/run-e2e` can pass preflight |

Run:

```bash
cd "<PRODUCT_ROOT>"
test -f .gitmodules && grep -q ai-rules .gitmodules && echo "submodule: yes" || echo "submodule: no"
ls -la .cursor 2>/dev/null || echo "no .cursor"
test -f ai-rules-sync/sync.sh && echo "ai-rules-sync: yes" || echo "ai-rules-sync: no"
test -d docs/prompts && echo "docs/prompts: yes" || echo "docs/prompts: no"
```

**Choose path:**

- **FIRST_TIME** — no `ai-rules` submodule, or greenfield product repo.
- **MIGRATE** — submodule missing but local `.cursor/` and/or `docs/prompts/` exist (typical LMS/flux cutover).
- **UPDATE** — submodule + symlink OK; user wants latest `main` or relink after clone.
- **REPAIR** — submodule present but `.cursor` missing, broken symlink, missing `ai-rules-sync/`, or stale registry paths.

Registry readiness is **report-only**: list each missing core file / Stack config key / topic file with the expected path. Do not author them here (product conventions are the product's to write — point at `/wire-e2e-preflight` for missing `scenario_test`, `e2e_dir`, `e2e_test`, Playwright, or testing-topic saved screen-script rules; bootstrap prompt for full greenfield registry). Until they exist, the `/run-*` commands stop at preflight.

If `dry-run`, print state + planned steps + `rg` hits for `docs/prompts|run-sync-bootstrap|run-delivery` (exclude `node_modules`, `.git`, `ai-rules`), then **stop**.

## 1. FIRST_TIME or MIGRATE

Execute only with user approval if the repo is not theirs or has unpushed work. Prefer a dedicated branch.

1. **Submodule** (from product root):

   ```bash
   cd "<PRODUCT_ROOT>"
   git submodule add -b main https://github.com/khobabc/ai-rules.git ai-rules
   git submodule update --init --recursive
   ```

   If submodule already exists, skip `add`; run `update --init --recursive` only.

2. **Replace `.cursor`:**

   ```bash
   # If .cursor is a directory, remove after confirming no unique files vs ai-rules/dotcursor
   diff -rq .cursor ai-rules/dotcursor 2>/dev/null || true
   rm -rf .cursor    # only when migrating from a real directory
   ./ai-rules/scripts/link-cursor.sh
   ```

   If `.cursor` is already a correct symlink, skip `rm`.

3. **Remove duplicate prompts:**

   ```bash
   rm -rf docs/prompts
   ```

   Optional: `diff -rq docs/prompts ai-rules/dotcursor/prompts` before delete; report product-only deltas to the user (may need an ai-rules PR first).

4. **`ai-rules-sync/`** (required — product-owned, isolated from the submodule):

   ```bash
   ./ai-rules/scripts/install-ai-rules-sync.sh
   ```

   Installs **`ai-rules-sync/README.md`**, **`sync.sh`**, **`hooks/post-merge`**, **`hooks/post-checkout`** from `ai-rules/examples/ai-rules-sync/`. Runs `sync.sh` once (submodule + link + local `git config core.hooksPath ai-rules-sync/hooks`).

   Remove legacy layouts if present: `.githooks/`, `scripts/sync-ai-rules.sh`.

   If the product has **`package.json`**, set:

   ```json
   "prepare": "bash ai-rules-sync/sync.sh"
   ```

   so the first **`pnpm install`** after clone enables hooks and fills `ai-rules/` without a separate onboarding step.

   In **`.gitmodules`**, under `[submodule "ai-rules"]`, set **`branch = main`** and **`ignore = all`**. Sync floats the checkout on `main`; the recorded gitlink is a fallback pin — do **not** treat local pointer drift as product work to commit (and do not discard checkout; that would roll rules back).

5. **Product docs** (edit in product repo only):

   - `docs/context-registry/workflow.md` — `docs/prompts` → `.cursor/prompts`; remove `/run-sync-bootstrap-prompts` row; remove `/run-delivery-audit` if present.
   - `AGENTS.md` — add submodule + `.cursor` pointer (see `ai-rules/examples/AGENTS.snippet.md`).
   - `README.md` — one line: clone → `pnpm install` or `bash ai-rules-sync/sync.sh`.
   - `rg 'docs/prompts|run-sync-bootstrap|run-delivery'` — fix any other hits under `docs/` (not under `ai-rules/`).

6. **Commit** (when user asked to commit): `.gitmodules`, `ai-rules` (SHA), `.cursor` symlink, **`ai-rules-sync/`**, deleted `docs/prompts`, registry/AGENTS/README edits, `package.json` prepare if added. Request `git_write`.

## 2. UPDATE (already adopted)

From product root:

```bash
git submodule update --init --recursive
git submodule update --remote ai-rules   # tracks ai-rules main; review diff before commit
./ai-rules/scripts/link-cursor.sh
./ai-rules/scripts/install-ai-rules-sync.sh   # refresh hook templates if bundle changed
bash ai-rules-sync/sync.sh
```

Re-run `rg` for stale `docs/prompts` in product `docs/`; fix if someone reintroduced paths.

Commit only the new `ai-rules` submodule SHA (and `ai-rules-sync/` if refreshed) when the user wants to pin the bump.

## 3. Teammate / fresh clone

**Committed in the product repo:** entire **`ai-rules-sync/`** directory (not inside the submodule).

| Event | Effect |
|-------|--------|
| **`git pull`** | Updates hook files in the tree. **`post-merge` runs** only if this clone already has `core.hooksPath=ai-rules-sync/hooks` (set by a prior `sync.sh` / `pnpm install`). When it runs, `sync.sh` fetches latest **`ai-rules` `main`** and relinks `.cursor`. |
| **`git clone`** | Hook files are present; **`post-checkout` runs** only after `core.hooksPath` is set (same as above). |
| **`pnpm install`** (`prepare` → `ai-rules-sync/sync.sh`) | Sets `core.hooksPath`, initializes submodule, relinks `.cursor` — **recommended first step** on a new machine. |

`core.hooksPath` is **local** git config (not pushed). `sync.sh` sets it idempotently whenever it runs.

Manual fallback: `git submodule update --init --recursive && ./ai-rules/scripts/link-cursor.sh`.

## 4. Do not

- Edit files inside `ai-rules/dotcursor` from the product repo (change ai-rules repo, then bump submodule).
- Hand-edit `ai-rules-sync/hooks/*` in the product repo (re-run `install-ai-rules-sync.sh` to refresh).
- Force-push or change git config except **`core.hooksPath`** via `ai-rules-sync/sync.sh`.
- Delete `docs/context-registry`, screens, tasks, or product docs.

## 5. Report

After run (or dry-run), summarize:

- State detected (FIRST_TIME / MIGRATE / UPDATE / REPAIR)
- Commands run
- Files changed
- Remaining `rg` matches for old paths
- Registry readiness: OK, or the list of missing files / Stack config keys
- Teammate note: pull updates hook **files**; hooks **execute** on pull after first `sync.sh` / `pnpm install`
- Suggested commit message
