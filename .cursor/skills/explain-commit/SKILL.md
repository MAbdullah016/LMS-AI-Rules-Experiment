---
name: explain-commit
description: >-
  Explain one git commit as a block-by-block walk-through: entry points first,
  then each end-to-end call in the order it happens, each function described once
  with a summary, its code in blocks, and what each block does. No line numbers,
  so the explanation survives later edits. Use when the user gives a commit hash
  and asks to understand, explain, or walk through it. Only when the user types
  /explain-commit or asks for this format.
disable-model-invocation: true
argument-hint: "<commit> [--scope <path-or-package>]"
---

# explain-commit

Explain what a commit does, so the reader knows what to look for while reviewing the code.
The output is chat text, not a file. Do not commit, edit the repo, or publish anything.

## 1. Read the commit

- `git show --stat <commit>` to see the files. Then `git show <commit> -- <non-test paths>`
  for the code. If `--scope <path-or-package>` is given, restrict both commands to that path.
  Tests are listed but not walked through, unless the user asks.
- If the commit message names a ticket, screen ref, or task id, and matching artifacts exist
  (`docs/tasks/`, `docs/screens/`), read the matching tasks entry and any `## Notes` /
  `## Feature check` / `## Learned from code` text for this commit. These explain *why*.
  Treat them as claims to check against the code, not as facts.
- Read the full current file for every function you will describe, not only the diff hunk.
  A hunk without its surrounding method misleads.

## 2. Find the entry points

An entry point is code the outside world calls: an HTTP route or handler, a scheduled job,
a message listener, a UI event the commit adds or changes that has no caller inside the
commit, a public method with no in-commit caller. Start with that outer door, then the
function it calls.

## 3. Build the call order

Walk from each entry point in the order its code runs. For each call:
- Describe the callee at its first appearance only. Later calls point back to it.
- Number the end-to-end calls: **Call 1**, **Call 2**, … in the order the caller makes them.
- Put a callee's own callees under it as **Call N-a**, **Call N-b**, …
- Database queries and storage calls are leaves. Show the query as written (SQL, ORM
  call, or store API) and say what they touch.
- Skip a callee that existed before the commit and did not change, unless the commit's behaviour
  depends on it. Mark each callee in the call order as **Changed** or **Unchanged** (check the
  diff hunks, not memory). An unchanged callee gets no code block: a one-line stub saying it is
  unchanged and which changed behaviour depends on it, e.g. "Unchanged. The owner check here runs
  before the name is read, which is why a non-owner gets 403." Show only the lines of a changed
  callee's code that the commit touched, plus the lines needed to read them; say which lines
  those are (by statement, not by number).

## 4. Output format

Use this shape, in this order:

1. **Entry point** heading with the file path. Under it, the route, handler, or listener code.
2. **Callee** heading (the method or function the entry point calls). Start with a **Summary**
   of one to three sentences: what the function is for and what it returns or changes.
3. Split the function into **blocks**, one per logical step (validation, setup, loop, answer
   building). For each block:
   - a code block with the meaningful code only: no braces-only lines, no blank lines, no
     imports or annotations unless they matter (a transaction, auth, or retry annotation does).
     Keep the code as written; you may join a wrapped call onto one line, but do not change
     its meaning or leave out a condition.
   - **What the block does:** a short paragraph explaining the whole block, including what
     happens on each branch. Not one note per line.
4. Each callee: a **Summary**, then its blocks, the same way. A callee that is a database or
   storage query gets one block with the query and an explanation of the filter.
5. **Do not use line numbers anywhere.** They drift. Name methods and the statement instead.
6. A closing **Noticed, not changed** section. List mismatches between the commit message,
   the task/spec claims, and the code; stale comments; and risks you saw. Say which of them
   you verified by reading and which you did not run. Never silently fix anything.

## 5. Rules for the wording

- Plain language first. Say what happens to the user or the data, then the mechanism. Use the
  repo's own terms (state names, field names) only where they are the vocabulary the reader needs.
- Every claim about behaviour comes from code you read. If you read a method only in part, say so.
- If a called method is not in the repo (a library, generated code), say what the name suggests and
  that you did not read its body.
- If the commit is large (many entry points), cover them in order and end with
  "Next: <entry point>. Say `continue` for the rest." Do not compress the rest into a summary.
- If the user gives a range instead of one commit, explain each commit in order, one section each.

## 6. Checks before you answer

- Every function named in a block has been described once, and before any block that calls it.
- Every callee is labelled Changed or Unchanged. An Unchanged callee has no code block.
- A Changed callee's code block shows only what the commit touched plus the lines needed to read it.
- No line numbers appear anywhere in the answer.
- Every database or storage call is shown with its query as written, not paraphrased.
- The Noticed section is present, even if it says "nothing found".
