# Commit spec grammar

Resolve to a range **`git log`** and **`git diff`** accept (inclusive of commits on the right/end of two-dot range).

| User gives | Resolve to |
|------------|------------|
| Full or abbreviated **SHA** (40/7+ hex, not pure digits) | Single commit: `<sha>^!` or `git rev-parse <sha>^!` |
| **Positive integer** only (e.g. `4`) | Last *N* commits on current branch: `HEAD~<N-1>..HEAD` (e.g. `4` → `HEAD~3..HEAD`) |
| **`A..B`** (refs, branches, tags) | Use as-is after `git merge-base` check if needed |
| **`^!`** suffix (e.g. `abc1234^!`) | Single commit (already explicit) |
| **Submodule** | `git -C ai-rules <same rules>` when user says commits are in the bundle bump |

**Wrong:** treat `2024` as SHA — if ambiguous, prefer SHA rules when hex-like; ask if it looks like a year/count mistake.

**Verify:**

```bash
git rev-parse --verify <ref>^{commit}
git log --oneline <resolved-range>
```

If zero commits, stop and report.
