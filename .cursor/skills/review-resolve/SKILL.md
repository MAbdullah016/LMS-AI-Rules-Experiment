---
name: review-resolve
description: >-
  After /review-order or /review-pack: classify Check cells, Open lines on
  findings, and flags with no row as lookup, runtime, or judgement; answer
  lookups with one targeted read each via fresh agents and file:line evidence;
  leave runtime and judgement open. Use when the user runs /review-resolve.
disable-model-invocation: true
argument-hint: "[<same target as the /review-order run>] [--base <ref>]"
---

# Review resolve

Take the **Check** cells, the **Open** lines on findings, and any **Flags with no row** line from a `/review-order` or `/review-pack` map and answer the ones that are a fact one targeted read away, so the reviewer does not redo those lookups. Everything else is handed back open.

**This is not a full code review.** It answers the questions the map already asked. It does not hunt for new defects, judge design, or read a file end to end. A bug noticed along the way goes on the **Noticed** line, not into a hunt.

## 0. Inputs

- The `/review-order` or `/review-pack` map in this conversation. If there is none, say so and stop; run `/review-order` first.
- The same range, resolved per [../review-order/change-range.md](../review-order/change-range.md). Reuse the map's range; print it back.

## 1. Split the questions

Walk every non-empty **Check** cell, every **Open** line on a finding, and every **Flags with no row** item. Classify each as one of:

| class | what it is | handled how |
|---|---|---|
| **lookup** | answered by reading named lines, a grep, or a read-only data query ("does this default apply elsewhere?", "who else imports this symbol?", "is this key registered?") | resolved in step 2 |
| **runtime** | only observable by running the code ("does focus survive a refresh?") | not answered; becomes a named unit or e2e candidate per registry **testing** topic when one exists |
| **judgement** | a product or design call ("is this much new styling acceptable?") | not answered; stays open |

One question per line. Split a compound Check cell into its questions first.

## 2. Resolve the lookups

Dispatch fresh (non-fork) subagents, batched by file so one agent reads one file's neighbourhood once.

- **Give each agent the question and where to look**, not your suspicion: the file, the line range the map's row points at, and the symbol. Not the map's verdict, not your draft answer, not the commit message.
- Tell it to read the lines the question needs plus the declaration it depends on, a base type, a default value, the caller — not the whole file.
- It answers `yes`, `no`, or `cannot tell`, with `file:line` evidence for each. `cannot tell` is never rounded up to `yes`.
- A question about another file's behaviour is answered from that file's code, not from its name or its doc. Where written docs and the code disagree, the code wins and the disagreement is reported.
- A database question uses a **read-only** query via an MCP or CLI the product documents (registry **data-layer** or **workflow** topic when present). If the MCP is configured but failing, stop and ask; if it is not configured, name the check under **Not run**.

Cap each agent. A batch that has not returned in a reasonable time is reported as unresolved, not waited on indefinitely.

## 3. Output

Print in the reply, one table and three one-line sections. Do not write a file.

```markdown
# Review resolve — <range as in the map>

| # | Question (from row N, finding N, or flags with no row) | Answer | Evidence |
|---|---|---|---|
| 3 | Does this default apply for other callers? | yes | `scroller.component.html:6`, default in base |
| 8 | Child selectable alone? | no | `list.component.ts:92` |

**Still open:** runtime — focus survives refresh (e2e candidate) · judgement — large new style block
**Noticed, not chased:** `x.ts:40` compares against a value its field never holds
**Not run:** schema not verified: no database MCP configured
```

Rules for the shape:

- **Every question from the map appears once**, answered in the table or listed under **Still open**.
- **A yes/no without `file:line` is not an answer.** Move it to Still open.
- **Never write "no issues" or "all checks pass".**
- **Still open, Noticed, and Not run are one line each**, items separated by ` · `. Write `none` rather than omitting a line. **Still open** is this report's leftover list. It is not a second copy of a finding's **Open** line.
- A `no` that contradicts what the map's Check implied is moved to the top of the table and marked with **!**.

## 4. Where this stops

End with one line naming what was left for the reviewer: how many questions were answered, how many are runtime or judgement, and that judgment and unfixed defects still need a normal review pass for anything the map never asked.
