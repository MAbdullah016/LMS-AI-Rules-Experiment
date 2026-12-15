# Scenario rows

How one row is written. `/feature-check` derives the list ([qa-scenarios.md](qa-scenarios.md)); `/run-e2e` maps the same rows. One file so the exam and the ticket check cannot drift.

A row is read later with **no** diff and **no** chat. It must say, on its own, what was true before, what was done, and what was looked at.

## Table

Write P0, then P1, then P2. Columns:

| # | Area | Scenario | Expected | Because | Auto | Run as |
|---|---|---|---|---|---|---|
| QA-01 | {screen or endpoint} | Given … Do … | Then … | {changed file; requirement ID} | none \| unit \| scenario | browser \| api \| human |

**Run as:** `browser` (a page this run can drive), `api` (a call this run can make), `human` (speech, a second device, a real account — what this run cannot observe). A state the run can set in the page (resize, text direction) is `browser`, not `human`. `/feature-check` puts every P0/P1 `browser` or `api` row in the saved test. A `human` row goes to `## Human verify`.

IDs are `QA-01`, `QA-02`, … per task, numbering straight through P0–P2.

## The three parts

Every row's **Scenario** cell has a **Given** and a **Do**; its **Expected** cell is the **Then**.

- **Given**: the state before, in concrete terms: who, which record, its state, its size or values, any setting that matters. Not "a complete item".
- **Do**: the action exactly as performed.
  - An API row names the method, path, caller, and every request field that selects the behaviour, flags included even when false or left out. Two rows that differ only in a flag must both show it.
  - A browser row names the screen, the control, and what was typed or picked.
- **Then**: what is observed. What a person sees or hears for a browser row; status and body fields for an API row; what must be unchanged when that is the point.

**Expected is what a person sees or hears, not how the code does it.** The mechanism belongs in **Because**. An Expected that names the mechanism passes whenever the code does what it was written to do.

**Expected comes from the spec, not from the code.** Cite the requirement, Layout note, or Acceptance bullet in **Because**. An Expected read off the changed code cannot fail. Where two spec files disagree, the more specific one wins; name the disagreement in the row.

## Rows that check another task's behaviour

A row that exists because this change touched code another feature uses, and checks that feature still behaves, starts its Scenario with **Regression ({taskId or screen ref}):** and says in **Because** what shared code puts it at risk.

## Names that mean two things

Where a word in the row has a product meaning and an everyday one, use the product's term and its request field, not the everyday verb.
