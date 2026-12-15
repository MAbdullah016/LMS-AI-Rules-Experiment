---
name: capability-delta-audit
description: >-
  From one or more git commits, derive an implementation-agnostic capability
  summary and emit a copy-paste handoff prompt for another agent/system to audit
  its skills and rules (plan only — no edits until human approval). Use when the
  user runs /capability-delta-audit, asks for a capability delta from commits,
  workflow parity handoff, or an audit prompt for another stack after ai-rules
  changes.
disable-model-invocation: true
---

# Capability delta audit (handoff)

Turn **git commit(s)** into a **portable capability delta** and a **handoff prompt** the human runs on **another** Cursor workspace, CLI agent, or bundle — where skill names and file layout differ.

**This skill does not edit files** in the current workspace unless the user separately asks to implement findings. Default deliverable: **markdown the user copies out**.

## Inputs

| Input | Meaning |
|-------|---------|
| **Commit spec** (required) | See [commit-spec.md](commit-spec.md). Examples: `abc1234` (one commit), `4` (last four commits on current branch), `v1.2.0..HEAD`, `main..origin/main`. |
| **Repo root** (optional) | Where to run `git`. Default: workspace root. If commits live in **`ai-rules/`** submodule, use that path (or `git -C ai-rules …`). |
| **Also audit here** (optional) | If user asks, run the handoff instructions **locally** after producing the prompt (same report shape; still no edits until approval). |

## Workflow

### 1. Resolve range (read-only git)

Follow [commit-spec.md](commit-spec.md). Then:

```bash
git -C "<repo>" log --format='%h %s' <resolved-range>
git -C "<repo>" log -1 --format='%B' <resolved-range>   # bodies when summarizing claims
git -C "<repo>" diff --stat <resolved-range>
```

Read enough of the patch (and commit messages) to understand **behavior and gates**, not file renames alone.

### 2. Derive capability delta (implementation-agnostic)

For each distinct **behavior cluster** in the range (often 1–4 items per commit, merge related commits):

Write a block using this shape (stable **ID** per cluster, e.g. `CAP-01`):

- **Problem** — what was missing or wrong (one sentence)
- **Behavior** — what the workflow must do now (observable)
- **Invariants** — rules that must not be violated
- **When it runs** — trigger / phase
- **Inputs allowed / forbidden** — e.g. intent from code only; no PR prose
- **Outputs** — what the next step or human gets
- **Why useful** — one line for the auditor

**Do not** anchor the delta in this repo’s paths, skill names, or § numbers in the main bullets. Optional appendix: “Reference implementation (ai-rules)” with paths for humans porting verbatim.

Policy vs mechanism: state **policy** in the delta; mention ai-rules files only in the appendix.

### 3. Build handoff prompt

Fill [handoff-prompt.md](handoff-prompt.md) with:

1. The capability delta from step 2 (IDs preserved)
2. Range note: short line listing commit hashes + subjects (for traceability)
3. Standard constraints: **audit only**, matrix output, assumptions list, proposed changes, **no implement** until human approves

Output the full handoff as a single fenced `markdown` block titled **Copy to other system**, plus a 2–3 sentence **Cover note** for the human (what range was used, how many capabilities).

### 4. Stop

Do not open PRs, edit skills, or “helpfully” port changes unless the user explicitly approves items from a prior audit.

## Quality checks

- Every **invariant** should be checkable yes/no on a foreign bundle.
- If the range is docs-only, say so; capabilities may be tone/process only.
- If the range mixes unrelated features, split IDs — do not one vague bullet.
- If `git` fails or the spec is ambiguous, ask one clarifying question; do not guess SHAs.
