---
name: review-pack
description: >-
  End-to-end PR or commit-range review: run /review-order, then parallel lenses
  (correctness, second-mechanism / duplication, written project rules), merge
  ranked findings with file:line evidence, and print intent plus the reading map
  with findings pinned to rows. Use only when the user runs /review-pack — costs
  far more than /review-order alone.
disable-model-invocation: true
argument-hint: "[<commit> | <commit>^! | <range> | <branch> | --working] [--base <ref>]"
---

# Review pack

`/review-order` says **what to read and in what order** and deliberately does not judge. This skill runs the map, adds three judgment lenses, and returns one page: **intent**, **findings**, **reading order**.

Range grammar: [../review-order/change-range.md](../review-order/change-range.md) — not restated here.

## 1. Build the map

Run **`/review-order`** for `$ARGUMENTS` (follow `../review-order/SKILL.md`, including confirming untracked files before a `--working` run). Keep its range, intent, commit-message check, flow, rows, connection map, and counts. Print the resolved range back.

The script draft over-counts on large branches. Apply [../review-shared/map-draft-corrections.md](../review-shared/map-draft-corrections.md).

If the map says **Stop after N**, the lenses below read only rows 1..N plus any contract row. Say so; do not review what the map told the reviewer to skip.

## 2. Run three lenses in parallel

Dispatch three fresh (non-fork) subagents in one message (`generalPurpose` or equivalent). Each gets: the range, the list of files it owns (from the map), the map's **Intent** and **Flow**, and the rule files named below. **Brief with facts** — paths, the range, rule text to apply — not your opinion of the code. Each agent reads diffs with `git diff <range> -- <files>`. Lens B also reads the whole class or module and runs the same-file procedure scan in [../review-shared/repo-consistency.md](../review-shared/repo-consistency.md). Other lenses read surrounding code only as needed.

| lens | question | reads |
|---|---|---|
| **A. Correctness** | Does it do what the intent says, on every input it can see? | [../review-shared/correctness.md](../review-shared/correctness.md) §1–3 (failure paths especially); findings only, no fixes |
| **B. One way** | Is any of this a second way of doing something the repo already does? | [../review-shared/repo-consistency.md](../review-shared/repo-consistency.md) |
| **C. Project rules** | Does it break a written rule for the tree it touches? | `.cursor/rules/*.mdc` that apply by glob; `docs/context-registry/` per that repo's index read order (registry **topics**, not section titles) |

**Large ranges: split each lens by layer or package.** When rows span multiple Stack-config layers or thousands of changed source lines, give each lens one agent per layer (up to six). Say how many agents ran.

Lens C checks the rule text, not a paraphrase. It must also flag comments that narrate the build rather than the system ([correctness.md](../review-shared/correctness.md) §4) and a source file changed with no test changed ([correctness.md](../review-shared/correctness.md) §3).

Shared canon index: [../review-shared/README.md](../review-shared/README.md).

## 3. Merge

Collect findings and drop any without evidence (`file:line` for the defect and, for lens B, for the counterpart). A shared procedure needs both copies at `file:line`. A plan line is not a counterpart ([LAYERING.md](../../../docs/LAYERING.md) § Second caller). De-duplicate across lenses; keep the strongest wording and tag it with the lenses that found it. Rank:

| level | meaning |
|---|---|
| **Block** | wrong behaviour, a broken written rule with user impact, or a security/portability trap |
| **Fix** | a second mechanism or duplicate of existing code; a missing test; a rule break without user impact |
| **Nit** | real but optional; list at most five, then a count |

**A topic appears once.** A question is an **Open** line on the finding it belongs to, followed by **To proceed** — the default used when the person later asks to proceed. When nothing is open, the finding ends with a **Do** line. There is no Raise list and no separate open-questions section.

A lens that could not settle something from the code (runtime-only, product call) still writes a finding. The finding text is the question, with **Open** and **To proceed**. Offer **`/review-resolve`** for an **Open** line that is a fact one read away.

**Write for someone who has not seen the change.** The first sentence says what goes wrong, in plain words. The file and line come after that. **Do**, **Open**, and **To proceed** each say what to do and why.

**A flag that becomes a finding is shown once.** Clear that row's Check cell, and drop the `●` on How it fits when the flag was the small-diff mark. If the flag sat on **Flags with no row**, drop it from that line. The Findings column may keep the finding's number.

Self-check before printing: each finding must be reproducible from its cited lines by someone who has not seen your reasoning.

## 4. Output

Print in the reply; write no file unless asked. Findings come first; the map keeps `/review-order`'s order exactly, with finding ids pinned to rows. Severity never reorders rows.

```markdown
# Review pack — origin/main...feature/x · 31 files → 9 to read
**Intent:** …
**Verdict:** 1 Block · 3 Fix · 2 Nit — or "no findings" when that is true.

## Findings
1. **Block** — Saving drops the in-progress answers when the request fails. `FooService.java:88`. *(A, C)*
   **Do:** Keep the answers on screen until the save succeeds, because a failed save currently clears them.
2. **Fix** — Two helpers format the same date. `foo.util.ts:12`, and an existing helper at `libs/shared/date.ts:40`. *(B)*
   **Open:** Which helper should remain?
   **To proceed:** Keep the shared helper and delete the new one.

## Reading order
**Flow:** …

| # | File (+test) | How it fits | Check | Code intent | Findings | Δ |
|---|---|---|---|---|---|---|

**Stop after N** — …
**Flags with no row:** … (omit this line when empty)
**Not reviewed:** rows after the stop line · <anything a lens did not reach>
**Skipped:** …
```

Rules for the shape:

- Every finding ends with **Do**, or with **Open** and **To proceed**.
- **Never write "no duplication" or "no issues" for an area.** Silence means "nothing found with evidence", and the line says which lenses ran.
- **Name what did not run**, e.g. "Lens B searched changed packages only".
- Keep it shorter than the diff it describes.

## 5. Clean up

Findings are proposals. Do not edit the code in this turn. When the person asks to apply findings, or to proceed on open findings, follow [../review-shared/apply-findings.md](../review-shared/apply-findings.md). If a finding shows that shared workflow docs are wrong or silent on a convention the lenses had to infer, say so in one line; recording it is the user's call.
