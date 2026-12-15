# ai-rules-sync (product repo)

Keeps the **`ai-rules`** git submodule and **`.cursor`** symlink in sync after clone, pull, or branch checkout.

Installed by **`/adopt-ai-rules`** (or `ai-rules/scripts/install-ai-rules-sync.sh`). Do not hand-edit hook scripts; refresh from the ai-rules bundle when adopting or bumping.

| Path | Role |
|------|------|
| `sync.sh` | Submodule init/update + `link-cursor.sh`; enables `core.hooksPath` (local) |
| `hooks/post-merge` | Runs `sync.sh` after `git pull` |
| `hooks/post-checkout` | Runs `sync.sh` after clone / branch checkout |

**Teammates:** `pnpm install` (if the repo sets `"prepare": "bash ai-rules-sync/sync.sh"`) or run `bash ai-rules-sync/sync.sh` once. After that, `git pull` runs the merge hook automatically.

Each sync checks out the latest **`ai-rules` `main`** (`git submodule update --remote`). You do not need manual submodule bumps for day-to-day rule updates.

Product **`.gitmodules`** should set **`ignore = all`** on `ai-rules` so the parent repo does not show a dirty submodule when the checkout is ahead of the recorded gitlink (the gitlink is a fallback pin, not day-to-day truth).

Manual: `bash ai-rules-sync/sync.sh`
