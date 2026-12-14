# EARS consistency — check categories

Apply after `ears_lint.py`. Severity guidance is normative for this skill.

## A. Schema and IDs

- Metadata **Ref** matches ID prefix (`T-05` → `R-T05-##`, `S-04b` → `R-S04b-##`). Hyphenation in the ref segment (`R-S-05-##`, `R-T-04-##`) is the same prefix. A spec with `Split from: {Ref}` keeps the parent's IDs. The prefix check uses that parent ref. Gaps are expected.
- Requirements are numbered groups in the order a person meets them. No EARS category headings. A numbered group heading, the unnumbered summary under it, and an unnumbered `Example:` line are not requirement IDs. A spec that still has `### Ubiquitous` / `### Event-driven` / `### Unwanted` is legacy: those three are required, and a spec that also has `## Code shape` should drop those headings (`EARS_HEADINGS`).
- One behavioral fact per bullet; no duplicate IDs; no orphan `R-*-*` references.
- Numbering: stable gaps OK; IDs are not renumbered to match reading order. Duplicate numbers or conflicting reuse is `error`.
- `## Code shape` present (`MISSING_CODE_SHAPE`): packages, **What this locks**, **What stays free**, a `Verify:` line. No source paths (`CODE_SHAPE_PATH`); test files belong on the Verify line. A legacy spec with `## Fit` and no `## Code shape` still passes: labels **In**, **Read**, **Write**, **Not here**, and one mermaid flowchart (`FIT_SHAPE`). Both sections together is `FIT_LEFTOVER`.
- Legacy Fit names no layer role (`shared-types`, `api-client`, `mock-data`) and no file path (`FIT_IMPLEMENTATION`). Code shape names real packages and contract members.

## B. EARS pattern hygiene

The sentence shows the kind. Pruned specs do not file lines under these names.

| Sentence | Lead pattern |
|----------|----------------|
| Always true on this surface | Declarative; SHALL / SHALL NOT |
| One event | **WHEN** …, the system SHALL … |
| One ongoing state | **WHILE** …, the system SHALL … |
| Prohibition | SHALL NOT, and not the inverse of another line with the same trigger |
| Parent owns it | **WHEN** the other screen …, placed with how this surface is opened |

- A flat requirement that uses **WHEN** or **WHILE** and has no SHALL → `warning`.
- Legacy headings: a Ubiquitous line that is purely trigger-driven → `warning`. An Event-driven line without **WHEN** → `warning`.

## C. Internal contradictions (same spec)

- Two requirements assign incompatible outcomes for the same trigger/state (e.g. open dialog vs SHALL NOT open).
- A prohibition that only restates the inverse of another line with the same trigger → `warning` (delete it).
- One trigger and one observable outcome (UI change, API call, or forbidden call) is one ID. An ID with none of those → `warning` (delete it).
- Time windows / one-shot timestamps: same policy constant everywhere; “first action vs amend” fields stay consistent across EARS that cite each other.
- Required vs optional fields: EARS vs the type block in API contracts. The API table cites that type name and does not repeat the JSON body. The example, when there is one, stays in Mock data.
- v1 constraints (integers only, no GET, no URL) stated once in EARS; structural sections must not imply the opposite.

## D. Behavior outside Requirements (template violation)

Scan Summary, Layout, Code shape, Navigation, and API contracts. Mock data may hold the one example per distinct body. Summary, Layout, and Code shape sit above Requirements.

- **SHALL** or **SHALL NOT** outside Requirements, with no EARS ID on that line → `warning` or `error` if implementers would follow that section over EARS. Summary and States may use ordinary “when” / “while”. Layout, Code shape, Navigation, and API contracts may not use WHEN or WHILE unless that same line cites an EARS ID.
- Layout is one frame per visible state when a page, panel, or dialog is shown. Each frame's name is a name from `## States` (on a piece, a name from the parent States table listed on this file's `States:` line), and each frame cites an EARS ID. No WHEN / SHALL in the wireframe. When no page, panel, or dialog is shown to a person, Layout is one line that there are no visible states. Response bodies stay in Mock data and API contracts. Frames of those bodies are a finding.
- `## Legacy behaviour` is an inventory with `file:line` evidence, plus `Covered:` and `Out of scope:` lines. `## States` is the name table. Neither section adds behavior. SHALL or SHALL NOT in either section is `BEHAVIOR_OUTSIDE_EARS`. WHEN or WHILE in Legacy behaviour is the same finding. Ordinary “when” / “while” in States, including the Entered when column, is not.
- A `Checked:` line in API contracts may cite `file:line`, or say there is no prior backend and name the consumer. `/run-design` writes that line, including when the backend is not in this repo, and then writes `## Code shape`. Code shape still names no source path. A parent whose `## Split` status is `Created` has no Code shape; that absence is not a finding.
- Code shape records packages and members. It does not add behavior. Legacy Fit records In / Read / Write / Not here and does not add behavior.
- Code shape marks, when present: **★** a contract or member that does not exist yet. Members of a ★ box are not also +. **◇** an existing member this gate calls and does not change. **+** an existing member this gate changes (visibility, move, or behavior). Judge marks from the spec. A + on a member the same spec treats as an unchanged call is a finding. A member placed in a box other than the contract the spec says owns it is a finding. These marks are not the task-file `+` new path and `~` extend marks.

## E. Structural alignment (not duplicate of EARS)

- Route / Type (page vs dialog): Navigation entry/exit matches EARS (no route for dialogs).
- API path params match Cross-screen scoping EARS.
- API contracts hold the type block. When this gate calls provider HTTP, they also hold one table: method, path, request type, response type, error status, error type. No provider HTTP means no table of local calls (those members are in Code shape) and no GET (`NO_HTTP_GET`). A fenced JSON body there is `JSON_IN_API` (the example belongs in Mock data). Named error bodies are type names in the API contracts block.
- HTTP status / error codes in the API table match EARS (named error bodies, 403/404/400 cases called out in Requirements).
- Response type names a type in API contracts; identical mutation bodies use one type name per the design rules.
- Legacy Fit **Read** is none while the API table lists a GET → `error` `READ_NONE_GET`. Each Fit **Write** line matches a row in that table. On a Code shape spec, a read the Summary or Code shape says this surface does not make must not appear as a GET.

## F. Cross-screen

- Prerequisite screen named in Metadata exists under `docs/screens/`.
- Each `R-{OTHER}-##` cite: ID exists in that spec; summarized behavior in target EARS matches source requirement (especially gates: enable/disable actions, POST rejection).
- Parent props pattern: child EARS, Summary, or the Code shape “not called” line say this surface does not fetch, while Mock data or the API table adds a detail GET → `error`. That line names the dropped GET. Legacy Fit **Not here** names it on a Fit-only spec.

## G. Common smells (overlay / data-layer flows)

- Child dialog or panel adds fetch-on-open when parent EARS already load the same fields (compare sibling overlays in the same flow).
- Validation or error codes documented only in Mock data or api-client notes, not in EARS.
- Shared enums or status fields used inconsistently across cited screens.
- Duplicate policy literals when EARS point at a single shared constant (e.g. `@lms/shared` in this repo).

## H. Out of scope (unless user asks)

- INDEX.md build order / sequence check (`/run-requirements`).
- Registry fact-check against code.
- Task `covers` maps and `## Code fit` in `docs/tasks/`.
