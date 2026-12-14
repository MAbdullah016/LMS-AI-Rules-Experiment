# Handoff prompt template

Replace `{{CAPABILITY_DELTA}}`, `{{RANGE_LINE}}`, and optional `{{REFERENCE_APPENDIX}}` when emitting the copy-paste block. Keep the **Role** and **Constraints** sections verbatim unless the user customizes them.

---

```markdown
**Role:** Audit your skills, rules, commands, and workflow prompts against the **capability delta** below (from another agent bundle). **Analysis and proposed change plan only** — do **not** edit files, create commits, or refactor until the human approves your report.

**Source range:** {{RANGE_LINE}}

**Capability delta (behavior — not file names):**

{{CAPABILITY_DELTA}}

**Your task:**

1. **Inventory** what you already have that maps to each capability ID (names and layout may differ — map by **behavior and gates**).
2. For each ID, report:
   - **Status:** Have / Partial / Missing
   - **Your equivalent** (paths or skill names)
   - **Gap** (which invariant or gate differs)
   - **Usefulness** (high / medium / low / skip) + one sentence why
   - **Proposed changes** (concrete; **no edits yet**)
3. **Inference check:** List anything you inferred beyond the delta. Mark *confirmed needed* vs *assumption — ask human*.
4. **Change plan (draft only):** Ordered edits you **would** make if approved (smallest diffs first; policy vs optional UX).
5. **Do not implement** until the human replies with explicit approval (e.g. “go ahead with items 1–3 only”).

**Output format:**

## Audit matrix
| ID | Status | Your equivalent | Gap | Usefulness | Adopt? (your rec) |

## Assumptions I made (please confirm)
- …

## Proposed changes (no edits until approved)
### CAP-…
…

## Questions for human (blockers only)
- …

**Constraints:**

- Prefer **equivalent behavior** over copying structure; scripts and section numbers are optional.
- If Partial, name the missing **invariant**.
- If you would delete or weaken an existing rule, say why and what replaces it.
```

{{REFERENCE_APPENDIX}}

---

**Reference appendix (optional — for porters only):**

```markdown
### Reference implementation (ai-rules)
{{REFERENCE_APPENDIX}}
```
