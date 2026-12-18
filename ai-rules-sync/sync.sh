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
# Track ai-rules main (local checkout; parent repo gitlink may lag until someone commits a bump).
git submodule update --remote ai-rules

if [[ -x "$ROOT/ai-rules/scripts/link-cursor.sh" ]]; then
  "$ROOT/ai-rules/scripts/link-cursor.sh" "$ROOT"
fi