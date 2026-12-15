---
name: commit-push
description: >-
  Stage, commit with a message derived from the current changeset, and push to
  the active branch upstream. Use when the user runs /commit-push, asks to commit
  and push, or wants changes committed with an auto-generated message.
disable-model-invocation: true
---

# Commit and push changeset

Commit **all relevant** staged/unstaged work on the current branch, then push. The commit message is **derived from the diff** (summary + why), not invented without reading changes.

## Safety (non-negotiable)

- **Never** update `git config`.
- **Never** `git push --force` to `main` or `master`; warn if the user explicitly requests force-push.
- **Never** skip hooks (`--no-verify`, `--no-gpg-sign`) unless the user explicitly requests it.
- **Never** `git commit --amend` except when **all** of: user requested amend, HEAD commit was created in this session by you, commit not pushed. If a hook failed, fix and **new commit** — do not amend.
- **Do not** stage likely secrets (`.env`, `credentials.json`, `*.pem`, etc.); warn if the user asked to include them.
- **Do not** create an empty commit when there are no changes.
- **Nothing to commit:** report a clean working tree and skip the commit; push only if unpushed commits exist.

## Workflow

### 1. Inspect (parallel)

Run in one turn:

```bash
git status
git diff
git diff --staged
git log -5 --oneline
git branch -vv
```

Note: current branch, tracking remote, staged vs unstaged, untracked files.

### 2. Derive message

- Read the **full** changeset (staged + unstaged + untracked you will add).
- Match recent `git log` style (imperative subject, ~50–72 chars when possible).
- **Subject:** one line — what changed at a high level (e.g. `docs: add S-03 task decomposition and data-model progress join`).
- **Body (optional):** 1–3 bullets for distinct areas (docs vs code); focus on **why**, not file lists.
- If the user added a **focus** hint after `/commit-push` (e.g. `focus: data-model`), weave it into the subject or first bullet.

### 3. Stage

- `git add` paths that belong to this changeset.
- Exclude secrets and unrelated junk (`.DS_Store`, local-only artifacts) unless the repo already tracks them intentionally.

### 4. Commit

Use a HEREDOC:

```bash
git commit -m "$(cat <<'EOF'
Subject line here.

Optional body bullet or sentence.

EOF
)"
```

If the commit hook modifies files, fix if needed and create a **new** commit (no amend unless amend rules above apply).

### 5. Push

```bash
git push
```

If the branch has no upstream: `git push -u origin HEAD` (request `git_write` and `network` permissions).

Do **not** push to a different branch than `HEAD` unless the user explicitly names one.

### 6. Verify

```bash
git status
```

Report: branch name, commit hash (short), push result, anything left unstaged.

## Failure handling

| Situation | Action |
|-----------|--------|
| Pre-commit hook fails | Fix reported issues, **new** commit |
| Push rejected (non-fast-forward) | Stop; explain; suggest pull/rebase — do not force-push without explicit user request |
| Nothing to commit | Say so; offer to push if local commits ahead of remote |
| Only untracked secrets | Refuse to commit; list paths |

## Examples

**Docs-only decomposition**

```
docs: add S-03 lesson list tasks and progress fixture graph

Extend data-model for StudentLessonProgress join; Phase 2 task DAG for student portal.
```

**Mixed types + api-client**

```
feat(student): add subject lessons loader and shared types

Support S-03 list endpoint compose from enrollment and lesson fixtures.
```
