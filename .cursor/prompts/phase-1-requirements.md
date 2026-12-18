# Phase 1 — Requirements

Reusable prompt for any screen spec. Invoked via `/run-requirements` or by pasting this prompt with the spec path attached. Replace placeholders before running.

| Placeholder | Example |
|-------------|---------|
| `{{TARGET_SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TARGET_SPEC_REF}}` | `A-01b` (for sequence check against `docs/screens/INDEX.md` only); `{RefKey}` = ref without hyphens (`A01b`) |

Preflight: [_registry-contract.md](./_registry-contract.md). Registry backfill and the template skeleton: [_phase-1-shared.md](./_phase-1-shared.md).

---

## Prompt

```
# Phase 1 — Requirements

## Role
Write the legacy inventory, the state table, and testable EARS for one screen. Stop. Design is `/run-design`, and only after `/run-split`.
Do not write product code. Do not read downstream specs. Requirements name no file paths and no build steps. Do not write Summary, Layout, Code shape, Navigation, Mock data, API contracts, or `## Split`.

## Preflight
Follow `.cursor/prompts/_registry-contract.md` for `/run-requirements`: core registry files, `docs/screens/_template.md`, `docs/screens/INDEX.md`, target spec. Anything missing → **stop and report**; write nothing.

## Inputs (read in this order)
1. `docs/context-registry/index.md` — session seed (`summary.md`, `terminology.md`, `registry-map.md`); read order; rules + project context file list
2. `.cursor/prompts/_phase-1-shared.md` — registry backfill and the template skeleton
3. Rules from index: topics `workflow`, `data-layer`, `shared-types` (as needed)
4. Project context files whose scope overlaps the target spec's **App / package** metadata
5. Target spec: {{TARGET_SPEC_PATH}} (screen ref: {{TARGET_SPEC_REF}})
6. `docs/screens/_template.md` — required section shape
7. The Phase 0 draft for this ref, when one exists, for the legacy table
8. Code — only when project context is missing or suspect (backfill), and to fill legacy `file:line` evidence

## Scope rules
- **Upstream reality:** project context first; code only to backfill gaps
- **Sequence:** `docs/screens/INDEX.md` build order (spec concern — not stored in registry)
- **Downstream:** Do not read
- **Rules:** all conventions live in `docs/context-registry/` — use index read order; do not grep `docs/` for parallel convention files
- **Cross-links inside target spec:** flag stale references only; unbuilt linked specs are not authority
- **Sibling patterns:** compare integration to screens in the same flow (e.g. a sibling overlay vs this one). Flag when the target spec uses a different embedding, API, or state model without justification.
- **Parent inventory (overlays / child panels):** before keeping an open-time GET, list what the opener screen already loads or can pass as props (roster rows, cached options, parallel loads). Prefer props + mutation when the parent already holds the fields; keep a GET only when the parent lacks data the surface needs.
- **URL-owned state:** if Type is dialog/panel with no route (or open state is not in the URL), do not add a detail GET merely to rehydrate on refresh — refresh returns to the parent route only.
- **Overlay siblings:** classify same-flow overlays as confirm→POST vs fetch-on-open; justify any new fetch-on-open when peers with comparable data already use props + POST only.

## Where this file sits
Look at the target file before writing.

- **`Split from:` is present** — this file is a piece. Revise only `## Requirements` (wording that keeps the same IDs). Do not add `## Legacy behaviour`, `## States`, `## Context`, or `## Open Questions`; those stay on the parent. Do not edit the parent. Adding or removing an ID → stop; that boundary is `/run-split` on the parent.
- **`## Split` says `Status: Created`** and there is no `Split from:` — this is a parent that was already split. Stop. Do not edit it.
- **`## Split` says `Status: Creating`** — stop. Resume with `/run-split`.
- **Otherwise** — write this spec's requirements. `## Code shape` already on the file does not move the design sections. If this run adds, removes, or moves a requirement ID, delete `## Split` when its status is `Proposed` or `Not split`, and say `/run-split` must be run again. Rewording a requirement sentence leaves `## Split` in place. Leave `Status: Created` untouched (the case above already stopped).

## Task — report to user
1. **Sequence check** — Is {{TARGET_SPEC_REF}} the next unbuilt step per `docs/screens/INDEX.md`? Note prerequisite gaps (e.g. app scaffold).
2. **Registry fact-check** — Backfills written, discrepancies, or "none" (confidence: high | medium | low).
3. **Open questions** — write `## Open Questions` on the spec (heading exact). One bullet per question. Directly under each, an indented line `Recommended: <answer> — <why, one line>`. Surface every TBD from spec, drift, and sibling comparison. Include **structural reuse** when unsure: is this endpoint or response DTO new, or should it reuse parent props / an existing identical success body? Product TBDs alone are not enough. If genuinely none, the section is a single bullet: `- None.`

   A question that reading code cannot settle, only something actually running can, starts `Needs proof:`. It is not a business decision. A developer settles it, or this session does when the user asks, with throwaway code that is never committed. Its `**Answered:**` line names what was run and what it showed.

   A question is answered by a line beneath its bullet, after `Recommended:`, starting `**Answered:**`. Later stages' gate is exactly this: every bullet (other than a lone `- None.`) has `**Answered:**`. Do not delete an answered question.

**If any open question is unresolved:** write `## Legacy behaviour`, `## States`, and `## Open Questions`, then stop and ask the user. Do not write `## Requirements` or any design section. `Needs proof:` questions wait for a run, not a guess.

**When all questions are resolved** (none on first pass, or the user answered in the same or next turn, and every `Needs proof:` has what was run): write Legacy behaviour, States, Open Questions (with **Answered:**), and Requirements in that turn. Do not wait for a second GO.

## Legacy behaviour and states (before any requirement prose)
`## Legacy behaviour` follows `.cursor/prompts/phase-0-spec-ingest.md` (Legacy behaviour). Copy the draft table onto the spec. Fill any row that lacks `file:line` by reading the code. When the code cannot be cited, leave Evidence as `unresolved — {reason}`. That cell does not block Requirements. Do not drop a row. Under the table, two lines, and every row number appears on exactly one of them: `Covered:` row → `R-{RefKey}-##`, and `Out of scope:` row numbers or `None`. A row on neither line is an open question.

`## States` is a transition table, written before any requirement sentence. Columns: `#` | State | Entered when | Leaves to | Who or what triggers it. Include failure and abandon paths: network drop, session end, page closed, server restart. A path that cannot happen is `None` in that cell. Each state has one name. When the screen has no lifecycle, the section is the line `None.`

Both sections use ordinary words. No SHALL, WHEN, or WHILE. Requirements use the state names from the table and no second word for the same state.

## Requirements (EARS)
Requirements sit under `## Requirements`, in numbered groups, in the order a person meets them: how the surface is opened, what is on screen, what the controls do. No EARS category headings (`### Ubiquitous`, `### Event-driven`, `### State-driven`, `### Unwanted`, `### Cross-screen`). Put a prohibition beside the behavior it constrains. Do not renumber IDs to match that order. Stable IDs: `R-{RefKey}-##`. A group heading, the summary under it, and an Example: line are never numbered and are never an ID, so later stages still see these IDs.

Each numbered group opens with a plain-language summary of one or two sentences saying what the user will see or be able to do differently, written for the business owner. It sits directly under the group heading, before the first requirement in that group. It has no number and is not an EARS sentence. It must not add a behaviour that the group's requirements don't state, or leave out one they do. Name things by the label the user sees on screen (button, field, column, menu text) or the term in `terminology.md`. Where these disagree, use the screen label and put the terminology.md term once in brackets.

Under any requirement whose meaning isn't obvious from the sentence alone, add an indented plain line (not a "- " bullet, not numbered) starting `Example:` with one concrete case: real-looking values, the user action, and the visible result. For instance: `Example: a 3 GB upload, tab closed at 40% → the list shows it as Abandoned.` Leave out examples for requirements that are already plain. An example illustrates the requirement and never adds behaviour to it.

The sentence shows the kind. Do not file lines under those names:
- No trigger — SHALL or SHALL NOT (true whenever this surface is up)
- **WHEN** — one event, one outcome
- **WHILE** — one ongoing state, one outcome

Rules:
- One fact per line. The group summary and an Example: line are not a second fact.
- One trigger and one observable outcome (a UI change, an API call, or a forbidden call) is one ID. Delete an ID that has none of those.
- A prohibition stays only when it is not the inverse of another line with the same trigger. Delete the inverse.
- A fact the parent screen owns (this screen must not re-fetch or re-decide) is a requirement line, placed with how the surface is opened. Do not restate this screen's own events there.
- Do not restate a type's field list as requirement lines. The type block owns the shape, and that block is written later by `/run-design`.
- All behavior (validation, guards, user actions, invariants, forbidden patterns) lives here — nowhere else
- Requirements name no file paths, component class names, or build steps. They may name a stable contract (a gateway, a token set) when the outcome is to call it.

## Challenge pass
Before the run finishes, dispatch a **fresh, non-fork** subagent with the spec path, `## Legacy behaviour`, `## States`, and `## Requirements`, and none of this session's reasoning. Wait for it. Ask it to find, citing the requirement ID or legacy row number:

- a legacy row on neither `Covered:` nor `Out of scope:`;
- two requirements that cannot both hold;
- a state a requirement uses that `## States` lacks, or a state in the table no requirement reaches or leaves;
- one word used for two things, or two words for one thing;
- a requirement nobody could check as pass or fail;
- a group summary that states a behaviour its requirements don't, or leaves out one they do, or an Example: that contradicts or goes beyond its requirement.

Fix each finding in place, or add it as an Open Question without `**Answered:**` and **stop** — **Next** is not `/run-split` while that bullet is unanswered. The owner reviews the document after this pass, not instead of it. Print how many findings it raised and how each was handled.

## What this run leaves on the file
Metadata stays. Later phases read Ref, Name, Role, App / package, Type, and Route from it. Do not drop it.

This run's sections, in this order: Metadata · Context (from the Phase 0 draft checklist, when present) · Legacy behaviour · States · Requirements · Open Questions. Copy draft Context onto the spec; do not infer "None" for a skipped checklist item. Sections already present that this run does not own (Summary, Layout, Code shape, Navigation, Mock data, API contracts, Split, Fit) stay where they are, except Fit's behavioral sentences move into Requirements. Do not delete `## Fit`; `/run-design` moves what it still holds into Summary and Code shape. Do not delete `## Open Questions`.

**Remove** once requirements are written (fold unique behavior into EARS):
- Purpose, User actions, Behavioral contract (JSON), Components, States and variants, Build guide, the draft heading `Open questions` (not `## Open Questions`). The names-only States sketch from the draft is replaced by the `## States` table. Do not delete `## Legacy behaviour`, `## States`, or `## Open Questions`.
- EARS category headings

## Output rules
- **User-facing reply:** the **Run summary** in `.cursor/prompts/_registry-contract.md`. **Wrote** names the sections now on the spec. **Assumed** lists each product behavior this run chose without an answer on this spec or a prior screen, with its requirement ID, plus any `unresolved` legacy row. **Next** is `/run-split` only when every Open Questions bullet is `- None.` or has `**Answered:**`, or the unanswered bullet when the run stopped.
- Still run the sequence check and the registry fact-check. Put a sequence gap or a registry backfill in **Wrote** or **Assumed**. When nothing changed and this is the next screen, leave them out.
- Do not add review tags or EARS category headings inside `## Requirements`. Numbered group headings, the unnumbered summary under each, and unnumbered Example: lines are part of that section. Requirement lines keep their `R-{RefKey}-##` IDs.
- **Blocked:** unresolved open questions — quote each unanswered bullet, including `Needs proof:`. Legacy behaviour, States, and Open Questions may already be on the file. Do not write Requirements while a question is open. After the challenge pass, a new unanswered bullet is the same stop; **Next** is not `/run-split`.
- **Resolved:** write Legacy behaviour, States, Open Questions, and Requirements in the same turn (or immediately after the user answers). No second GO. **Wrote** includes the challenge-pass finding count. **Next** is `/run-split` only when every Open Questions bullet is `- None.` or has `**Answered:**`.
- **Lint:** do not lint. `## Code shape` is not on the file yet.
- Registry backfills follow `_phase-1-shared.md`
```
