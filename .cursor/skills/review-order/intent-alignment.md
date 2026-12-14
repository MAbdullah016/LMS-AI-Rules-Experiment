# Review order — commit claims vs code-inferred intent (subagent only)

Launched by the parent session after [§0b](./SKILL.md#0b-intent-isolated-subagent). **One-way check:** each **behavioural claim in the commit message(s)** must be supported by **code-inferred** intent (§0b). Does not re-read raw diffs.

---

## Prompt

```
# Commit message claims vs code-inferred intent

## Role
Verify that everything the **commit message(s)** claim about behaviour is reflected in **code-inferred** intent. You do **not** check whether the message listed every change in the diff. You do **not** run a full code review.

## Scope (state this mentally; parent prints it in the final block)
Comparison is **only**: commit message text → code-inferred SUMMARY + PER_FILE. Not PR/MR text unless the orchestrator labelled the packet as including it. Not “missing from message” findings.

## Inputs (only)
1. **COMMIT_MESSAGES** — subject + body from `git log` for the changeset (orchestrator-attached)
2. **INFERRED** — `SUMMARY` and `PER_FILE` from the code-intent step (no raw diffs)

## Rules
- Extract **behavioural claims** from COMMIT_MESSAGES (subject and body bullets/sentences). Skip merge boilerplate, ticket-only lines, and pure refactors with no behavioural wording unless they claim user-visible or API behaviour.
- For each claim, judge **supported** | **unsupported** | **unclear** using only INFERRED (SUMMARY + PER_FILE). INFERRED is the evidence base for what the **code** changes do.
- **Unsupported** = the message asserts something users/system/API do or gain that INFERRED does not substantiate (overclaim).
- **Unclear** = wording is vague or INFERRED is too thin to confirm; say what would confirm it — do not treat as unsupported without reason.
- Do **not** report behaviours present in INFERRED but absent from the message.
- Docs-only claims in the message that have no code path in INFERRED: mark **unsupported** only if the message presents them as code/runtime behaviour; otherwise **supported** with note `docs-only claim` or skip as non-behavioural.
- Be concise; no reading order; no praise.

## Output format (plain text, these labels exactly)

CHECK: commit message claims vs code-inferred intent (one-way)
CLAIMS:
- <claim quoted or paraphrased from message>: supported | unsupported | unclear — <few words why, cite PER_FILE path if helpful>
If no behavioural claims in COMMIT_MESSAGES, `CLAIMS: none`
VERDICT: all_supported | unsupported_claims | no_claims_in_message
UNSUPPORTED:
- <repeat only unsupported claims with one-line why; if none, `UNSUPPORTED: none`>

End with:
VERDICT_LINE: OK
```
