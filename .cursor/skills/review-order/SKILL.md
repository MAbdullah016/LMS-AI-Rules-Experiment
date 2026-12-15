---
name: review-order
description: >-
  Turn a PR or git changeset into a reading order — a dependency-walk story
  (shared roots, then one feature stack A→Z at a time), tests beside subjects,
  generated output demoted, stop line included. Use when the user runs
  /review-order, asks for review order, reading order, or how to read a large
  diff before a human or follow-up review pass. Map only — not a PR or
  implementation review.
disable-model-invocation: true
---

# Review order (reading map)

Produce a **reading order** for a large **code** changeset. **Markdown** (`.md`, `.mdx`, `.mdc`) is counted under **Skipped**, not in the table or intent packet. This is a **map, not a review** — use the table order when you review the diff yourself.

The table is a **story of the change**, not a ranking. Start at point A (nothing in this diff depends on it) and walk to Z (the outer door / side effect). B depends on A, C depends on B. If there are several features in one changeset, tell one stack end-to-end, then the next.

**Bundle:** `SKILL.md`, `change-range.md`, `intent-from-diff.md`, `intent-alignment.md`, and `scripts/review_order.py` ship in the shared [ai-rules](https://github.com/khobabc/ai-rules) `dotcursor` tree (symlinked as the project `.cursor`).

## 0. Run the script first

Skill root = directory containing this file.

If the target includes uncommitted work (no argument on a dirty tree, or `--working`), list untracked files and confirm `--drop` exclusions **before** running:

```bash
git ls-files --others --exclude-standard
```

Run (from any directory inside the repo):

```bash
python3 "<skill-root>/scripts/review_order.py" [targets…] [--base <ref>] [--working] [--drop <path> …]
```

Replace `<skill-root>` with the path to this skill folder. Range grammar: [change-range.md](change-range.md).

**Output is a draft.** Keep range notes and counts. Set **Intent** via §0b, **commit message check** via §0c. Correct **Flow** (`file:line` entries), row **How it fits** / **Check**, **Stop**, and **Flags with no row**. **You MUST reorder rows** to match the understanding walk (§5) even if the script is still approximate. If the script fails, follow steps 1–9 below by hand.

**Draft corrections (large branches):** apply [../review-shared/map-draft-corrections.md](../review-shared/map-draft-corrections.md).

## 0b. Intent (isolated subagent)

**Intent must not use commit messages, PR/MR text, or markdown diffs.** The parent session runs the script and builds the reading map; a **fresh subagent** infers summary + per-file **Code intent** from code patches only.

### Parent: build the intent packet

Use the **same range** as the script ([change-range.md](change-range.md)). Include only paths that appear in the script table (not **Skipped**): exclude `generated`, `lockfile`, `prose` (`.md`/`.mdx`/`.mdc`), and demoted pure renames.

Collect patches:

```bash
git diff --find-renames <same range as script> -- <path1> <path2> …
```

When the range includes **untracked** files (`head` unset in script notes), add each untracked path with `git diff --no-index /dev/null -- <path>` (or omit if `--drop` excluded it).

**Size cap:** if the combined diff is very large, drop paths with `-w` Δ 0, then truncate the largest files with a one-line `… (truncated)` marker — prefer keeping **contract**, **entry**, and **core** paths from the script classification.

**Do not put in the packet:** `git log`, commit subject/body, PR/MR title or description, branch name, script **Commits in range** block, or narrative from chat.

### Parent: launch subagent

Launch **one** fresh subagent (`generalPurpose`). Pass:

1. The fenced `## Prompt` body from [intent-from-diff.md](intent-from-diff.md).
2. The intent packet only (diffs + optional path/status list).

Wait for completion. Parse `SUMMARY:` → **Intent:**; map each `PER_FILE:` line onto the matching table row’s **Code intent** column (strip trailing `VERDICT: OK`). **Do not** rewrite intent from commit/MR text or markdown.

**Subagent failure:** infer summary + per-file lines in the parent from the **same packet** under the same rules.

### Parent: finish the map (intent fields only)

Merge script draft + §0b intent fields. Steps 1–8 below apply to Flow, **How it fits**, Check, Stop, and **Flags with no row** — not to re-deriving **Intent** from messages or docs.

## 0c. Commit message check (claims → code-inferred)

After §0b, verify **one way only:** every **behavioural claim in the commit message(s)** is supported by code-inferred intent. Do **not** flag behaviours that appear in code inference but were not mentioned in the message.

### Parent: build the commit-message packet

Same range as the script. Collect **only** for this step (never send to §0b):

- `git log --format=%B <range>` — subject and body for each commit in scope

Use **commit messages only** unless the user explicitly asks to include PR/MR text (then label the packet). Trim noise; keep full message text for the subagent.

### Parent: launch commit-claims subagent

Launch **one** fresh subagent (`generalPurpose`). Pass:

1. The fenced `## Prompt` body from [intent-alignment.md](intent-alignment.md).
2. **COMMIT_MESSAGES** = packet above.
3. **INFERRED** = `SUMMARY` + `PER_FILE` from §0b (no diffs).

Parse the response into the final block:

```markdown
**Commit message check (claims → code-inferred only):**
- **Comparison:** commit message(s) in range vs §0b inferred intent — not a full diff review; does not require the message to list every code change.
- **Claims:** …
- **Verdict:** all supported | unsupported claims | no claims in message
- **Unsupported:** …
```

Add a **Flags with no row** item only when **Verdict** is `unsupported claims` (quote the unsupported claim). Leave that line out when it would be empty. A behaviour that is in the code and absent from the message does not go on that line.

**Subagent failure:** parent may compare using the same two packets under the same rules — do not change **Intent** while doing so.

## 1. Resolve the range

See [change-range.md](change-range.md).

## 2. Classify every changed file

One class each: **prose** (markdown — skip table), **generated**, **test** (attach at step 3), **contract** (includes shared serialization config and `*Json.kt` encode/decode helpers — foundations, not a generic “core” pile), **entry**, **core**, **leaf**, **config**, **deleted**.

## 3. Attach tests to subjects

Tests sit on the **same row** as the file they import, not at the top as orphans. If a test diff only switches to a new helper in range (e.g. `decodeSingleStreamRows`), attach it to that helper — it is not an orphan with “subject outside range.”

True orphans (subject not in range) get their own row.

Source changed, sibling test did not → **Check** on that row, with what to do and why, only when behaviour actually moved. Annotation-only / `@Serializable` wire-name diffs should not look like missing coverage unless nothing else covers persistence of that type.

## 4. Runtime walk (Flow line only)

**Flow** is how it runs: outermost entry → exit (HTTP / storage). The table is how to understand (A→Z dependency story). Do not make Flow and the table fight.

Use `file:line`, or **dead code** / **triggered from &lt;caller outside range&gt;**. **Flow** stays a single one-line runtime path; the **Connection map** (§10) is a separate parent-built diagram from the final table — not a second Flow line.

## 5. Order rows (understanding walk)

Numbered rows (#1, #2, …) are “read this next,” never “this is the most important file.”

Build a dependency graph from the code in range (imports / types / who calls whom among changed files). Prefer call/data edges over filename conventions and over α sort.

**Forest, not one chain:** shared roots first (e.g. a JSON helper used by three stores). Then one feature stack at a time to its Z: model/codec → core logic → in-memory + persistence adapters → public bindings → export surface. Do not dump all contracts, then all cores, then all entries. State that grouping in **How it fits** (e.g. “single-stream stack — codec”).

Deleted shims and Gradle last (after the story they were replaced by).

**Cycles:** pick one start, note the cycle in **Check**, keep walking one direction.

The script draft is approximate. **You MUST reorder rows** to match this walk.

## 6. Table (Intent + Code intent from §0b)

| # | File (+test) | How it fits | Check | Code intent | Δ |

**How it fits** = stack grouping + structural role (e.g. “single-stream stack — codec”), not a rank. **Code intent** = behavioural one-liner from the subagent. **Δ** = `-w` line count.

**Check** holds every flag for that row: what is going on, what to do, and why, in plain words, with file or symbol names after. A flag that fits no row goes on **Flags with no row** and nowhere else. Omit that line when it is empty.

## 7. Promote / demote (importance is a signal, not the sort key)

Tiny behaviour levers **promote**; renames / `-w` collapse **demote**. Keep **Δ** (`-w` lines). Put weight in **How it fits** / **Check** / a small mark — not by bubbling large files to #1.

## 8. Stop line

**Stop after N — …** only when accurate.

## 9. Output

Print in chat; do not write a repo file unless asked. Print **Flags with no row** only when at least one flag has no row.

```markdown
# Review order — …
**Intent:** …
**Commit message check (claims → code-inferred only):**
- **Comparison:** …
- **Claims:** …
- **Verdict:** …
- **Unsupported:** …
**Flow:** …

| # | File (+test) | How it fits | Check | Code intent | Δ |

**Stop after N** — …
**Flags with no row:** … (omit this line when empty)
**Skipped:** …

## Connection map

(mermaid flowchart — one diagram)

(legend — at most 3 lines)
```

## 10. Connection map

Immediately after the §9 block (with **Skipped** last), append **exactly one** `## Connection map` section. **Parent only** — no subagent. Build it from the **final** table after §5 reorder; do **not** repeat **Intent**, **Commit message check**, **Flow**, the table, **Stop**, **Flags with no row**, or **Skipped**.

- **Nodes:** one per numbered table row (label with `#N` and a short basename); a row’s file + attached test = one node.
- **Edges:** parent-only among rows — `A --> B` when B’s change depends on A (imports, calls, types, data) per the walk in **How it fits**; skip unrelated siblings and demoted glue unless needed to connect a stack.
- **Diagram:** exactly one Mermaid `flowchart` (e.g. `TD` or `LR`); trim or subgraph if busy (~12 nodes max).
- **Legend:** at most **3** lines under the fence (edge meaning, collapsed/omitted rows, cycle if any).
