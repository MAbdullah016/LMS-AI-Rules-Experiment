#!/usr/bin/env bash
# Product-local ai-rules submodule + .cursor sync. See ai-rules-sync/README.md.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
HOOKS_DIR="ai-rules-sync/hooks"

if [[ -d "$ROOT/$HOOKS_DIR" ]]; then
  current="$(git config core.hooksPath 2>/dev/null || true)"
  if [[ "$current" != "$HOOKS_DIR" ]]; then
    git config core.hooksPath "$HOOKS_DIR"
  fi
fi

if [[ ! -f .gitmodules ]] || ! grep -qE '^\[submodule "ai-rules"\]' .gitmodules 2>/dev/null; then
  exit 0
fi

git submodule sync --recursive 2>/dev/null || true
git submodule update --init --recursive ai-rules

if ! git submodule update --remote ai-rules 2>/dev/null; then
  if [[ ! -d "$ROOT/ai-rules/dotcursor" ]]; then
    echo "ai-rules checkout missing and remote fetch failed (check GitHub access to khobabc/ai-rules)." >&2
    exit 1
  fi
  echo "Note: using local ai-rules checkout (remote fetch unavailable)." >&2
fi

cursor_already_linked() {
  local link="$ROOT/.cursor"
  local dotcursor="$ROOT/ai-rules/dotcursor"
  [[ -e "$link" && -d "$dotcursor" ]] || return 1
  if [[ -L "$link" ]]; then
    local dest
    dest="$(readlink -f "$link" 2>/dev/null || readlink "$link" 2>/dev/null || true)"
    [[ "$dest" == *dotcursor* ]] && return 0
  fi
  # Git Bash on Windows: junction/symlink may not report as -L; bundle visible is enough.
  [[ -f "$link/commands/run-task.md" ]] && return 0
  return 1
}

if cursor_already_linked; then
  :
elif [[ -x "$ROOT/ai-rules/scripts/link-cursor.sh" ]]; then
  "$ROOT/ai-rules/scripts/link-cursor.sh" "$ROOT"
fi