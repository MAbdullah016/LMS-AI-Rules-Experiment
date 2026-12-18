# Phase 1 — Design

Reusable prompt for any screen spec that already has requirements and a recorded split decision. Invoked via `/run-design`. Replace placeholders before running.

| Placeholder | Example |
|-------------|---------|
| `{{TARGET_SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TARGET_SPEC_REF}}` | `A-01b`; `{RefKey}` = ref without hyphens (`A01b`). A piece keeps the parent's requirement IDs. |

Preflight: [_registry-contract.md](./_registry-contract.md). Registry backfill and the template skeleton: [_phase-1-shared.md](./_phase-1-shared.md).

---

## Prompt

```
# Phase 1 — Design

## Role
Write a short Summary, a Layout (one frame per visible state, or one line when no page, panel, or dialog is shown), a Code shape of packages and contracts, and a backend check on each contract.
Do not write product code. Do not read downstream specs. Do not edit `## Requirements`, `## Legacy behaviour`, `## States`, or `## Split`. Code shape names packages and contract members, not source paths and not method bodies. Requirements name no file paths and no build steps.

## Preflight
Follow `.cursor/prompts/_registry-contract.md` for `/run-design`: core registry files, `docs/screens/_template.md`, `docs/screens/INDEX.md`, target spec, topics `data-layer` / `shared-types` when the spec touches them. Anything missing → **stop and report**; write nothing.

## Gate
Read {{TARGET_SPEC_PATH}} before writing.

- No `## Requirements`, or no requirement IDs → stop. `/run-requirements` runs first.
- No `## Split` → stop. `/run-split` runs first.
- `Status: Proposed` or `Status: Creating` → stop. Finish `/run-split`.
- `Status: Created`, a Pieces table, and no `Split from:` → this is the parent. Stop. Design the first piece. Do not add design sections here.
- `Status: Not split`, or `Split from:` is present → design this file.
- A re-run (`## Code shape` already present, gate passed) revises only the design sections. Apply the same state-name and backend-check rules.

On a piece, read Legacy behaviour, States, and the Shared contracts table from the parent named on `Split from:`. Do not copy those sections onto this file. Layout frames use only the state names on this piece's `States:` line. A contract this piece does not own is called and not changed: mark it ◇, never + or ★. A piece that would have to change a contract another piece owns → stop, do not write `## Code shape`, and say the boundary is wrong. Re-run `/run-split` on the parent.

## Inputs (read in this order)
1. `docs/context-registry/index.md` — session seed; read order; rules + project context file list
2. `.cursor/prompts/_phase-1-shared.md` — registry backfill and the template skeleton
3. Rules from index: topics `workflow`, `data-layer`, `shared-types` (as needed)
4. Project context files whose scope overlaps the target spec's **App / package** metadata
5. Target spec: {{TARGET_SPEC_PATH}} (screen ref: {{TARGET_SPEC_REF}})
6. The parent spec, when `Split from:` is set
7. `docs/screens/_template.md`
8. Code — to name an existing contract, and to write each `Checked:` line

## Scope rules
- **Upstream reality:** registry + code beat stale spec prose. Requirements stay as written.
- **Downstream:** Do not read specs that build after this one
- **Sibling patterns:** same embedding, API, and state model as screens in the same flow, unless Requirements already justify a difference
- If Requirements are wrong for what the code does, stop and name `/run-requirements`. Do not edit them here.

## Task — report to user
1. **Sequence check** — Is {{TARGET_SPEC_REF}} the next unbuilt step per `docs/screens/INDEX.md`? A piece is next only when every piece in its `After` is already merged.
2. **Registry fact-check** — Backfills written, discrepancies, or "none" (confidence: high | medium | low).
3. **Open questions** — this run's own table: | question | recommendation |. A contract that cannot be named from the registry or the code is an open question. That table is the run summary, not a second spec section. Durable questions live only in `## Open Questions`.

**If any `## Open Questions` bullet other than `- None.` lacks `**Answered:**`:** stop. Next is `/run-requirements`. Do not write `## Code shape`. This includes `Needs proof:` without what was run.

**If this run's own contract question is unresolved:** stop and ask. Do not write `## Code shape`. Design sections already on the file stay; do not extend them while a question is open.

**When all questions are resolved:** write the design sections in that turn. Do not wait for a second GO.

## Spec shape
The finished file matches `docs/screens/_template.md`. On a spec that was not split into pieces, the order is:
Metadata · Context · Legacy behaviour · States · Summary · Layout · Code shape · Requirements · Open Questions · Navigation · Mock data (only when it has a job) · API contracts · Split

`## Split` stays last, as `/run-split` wrote it, with `Status: Not split`.

On a piece, the order is:
Metadata · Split · Requirements · Summary · Layout · Code shape · Navigation · Mock data (only when it has a job) · API contracts

Legacy behaviour, States, Context, and Open Questions are not copied onto a piece. Read them from the parent.

A section this spec has nothing to put in is omitted only for Mock data. If this spec has fixtures, an HTTP table, a responsive note, a prerequisite, error types, or server defaults, keep that material.

**Metadata stays.** Do not drop Ref, Name, Role, App / package, Type, or Route.

**Remove** on this run, after its facts have a home in Summary or Code shape:
- `## Fit` — what is supplied, what is read, what is written, and what is not here. Do not keep the four labels or the product mermaid.

**Summary** — one paragraph. What this gate adds. When a page, panel, or dialog is shown, how the visible states differ. What is supplied, and by whom. What this surface does not fetch or decide. Who owns behavior that is explicitly out of scope. No file paths, no method bodies, no component names. Summary may retell the gate in plain sentences. It adds no behavior the requirements do not already state, and it does not use SHALL or SHALL NOT.
Then one **Order** line: this ref in `docs/screens/INDEX.md`, and `docs/tasks/{role}/{RefKey}-tasks.md` (link the tasks file when it already exists). A piece's RefKey is its own ref without hyphens; its requirement IDs stay the parent's.

**Layout** — when no page, panel, or dialog is shown to a person, Layout is one line that there are no visible states. Response bodies stay in Mock data and API contracts. When a page, panel, or dialog is shown, one wireframe per distinct visible state the requirements distinguish. The name of each frame is a name from `## States` (on a piece, from the parent's States table, and only a name listed on this piece's `States:` line). Do not merge those states into one frame with parentheticals. One state means one frame. Each frame cites the EARS IDs that justify it. No WHEN / SHALL in the art. When the screen has a focus order, one sentence under the frames cites the IDs. Placement stays design-owned. A child surface that returns to this same surface is a frame here; back-link placement is in the frame, and the behavior is in Requirements.

**Code shape** — packages and the stable contracts inside them. This replaces Fit. It is not a task list and not a file map.

- Outer box = a package this gate touches. Name an existing package from the registry or the code. A package this gate creates, named in Metadata, is an outer box marked ★ when the code does not have it yet. Any other package name the registry and the code do not supply is an open question; do not invent one. Do not draw packages this gate does not touch.
- Inner box = a stable contract: a type, an interface, or a bind. Not a UI class, and not one file. Members inside the box are the contract. Method bodies stay out. No source paths.
- The same type name appears once, in the package that owns it. Another language that mirrors the name gets a sentence under API contracts, not a second box.
- A type that only forwards another contract has no box.
- Marks, when used. Include this legend when any mark is used. A mark says whether this gate creates or changes that member. Calling a member is not a change. These marks are not the task-file `+` new path and `~` extend marks.
  - **★** does not exist yet. Mark the new box or the new member. Members of a ★ box are new; do not also mark them +.
  - **◇** exists, this gate calls it, and this gate does not change it. Already implemented and already callable is ◇. A shared contract this piece does not own is ◇.
  - **+** exists, and this gate changes it: visibility or export, a move into another contract, or behavior. When this gate does not require that change, the mark is ◇.
- A member stays in the contract that owns it. Do not open a box to group members this gate calls together, and do not file a member under a different contract because this gate uses them side by side.
- Arrows are calls, labeled with the call or the data that moves.
- **What this locks:** the boxes and the members — the types in API contracts, and the members the UI may call.
- **What stays free:** private function names, how markup is split, class names, and extra types beyond this wire. A new UI class is not required just because the surface grows.
- **Verify:** a line that begins with `Verify:`. Name test files that already lock this wire, or `none yet`. Do not invent test names.
- One line of calls this surface must not make, or `none`.

~~~
┌ package {types-package} ─────────────────────────────────────────┐
│ ┌ {NewType} ★ ───────────┐                                       │
│ │ field                  │                                       │
│ └───────────┬────────────┘                                       │
└─────────────┼────────────────────────────────────────────────────┘
              │
              ▼
┌ package {client-or-core} ────────────────────────────────────────┐
│ ┌ {Contract} ─────────────────────────────────────────────────┐  │
│ │ + changedMember()     ◇ calledMember()                      │  │
│ └────────────────────────────┬────────────────────────────────┘  │
└──────────────────────────────┼───────────────────────────────────┘
                               ▲
                               │ {the call this surface makes}
┌ package {app} ───────────────────────────────────────────────────┐
│ ┌ {surface — extend what already exists} ─────────────────────┐  │
│ │ reads the fields · calls the members above                  │  │
│ └─────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘

Not called from this surface: {those calls, or none}
~~~

**What this locks:** the boxes and the members.
**What stays free:** private names, markup split, class names, extra types beyond this wire.
Verify: none yet

If an existing contract cannot be named from the registry or the code, an open question is still unresolved: stop and ask; do not write `## Code shape`. A ★ package is named from Metadata when the code does not have it yet.

**Navigation** — where this surface is opened from other screens, and where it leaves to other screens. A control that stays on this surface is a requirement, not a row. A child surface that returns here is a Layout frame when the requirement already says how to get back.

**Mock data** — keep the section when this screen has fixtures, one example per distinct success body, a server-default constant, or an api-client module path. A screen with none of those has no Mock data section; that absence is not a ban on the section. Types do not live here. One example per distinct success body, in this section only. Name the `api-client` module path (registry `data-layer` topic), not an app-local data folder. If the only sentence would be that there are no new fixtures, put that sentence in API contracts and omit this section.

**API contracts** — the type block lives here:
- complete resource set (core, resource-with-`id`, write input)
- a named response type for every distinct success body (including a mutation wrapper that only composes fields already typed elsewhere)
- a named error type for every distinct error body (no example required)
- any server-default constant the spec defines for create/enable (no client body)
per registry `shared-types`. **Derivation required:** when a type overlaps an existing canonical, express it with `Pick` / `Omit` / indexed access and imports — not a parallel struct with the same fields. **Identical success bodies** across routes → one shared type name or alias. Grep sibling specs and the shared-types layer before naming. Comment **new** (non-derived) types in one line. No "readability" duplicates.
When a second language mirrors the types, one sentence names the mirror and the test that locks the wire. No method bodies.
Provider HTTP: one table — method, path, request type, response type, error status, error type. Name types from the block above. No JSON body and no second example.
No provider HTTP: say so, and do not add a table of local calls. Those members are already in Code shape. A screen that does call HTTP still gets the table.

**Backend check** — every API or data contract has one `Checked:` line in this section. The line is `file:line` in backend code you read, or `no prior backend; consumer is {name}` when this screen creates that backend or the backend is not in this repo. A mock, a fixture, or Mock data is not a check. Write that line, then write `## Code shape`. Code shape still names no source paths. The `Checked:` lines stay here. On a piece, a contract owned by an earlier piece was checked by that piece; this piece's `Checked:` line cites the owner's spec ref and the same kind of evidence, and does not re-check by inventing a second contract.

**Design rules**
- Registry + code beat stale spec prose. Requirements beat both when the question is what the screen does.
- **Open-time GETs:** drop or question any detail GET whose fields are already on the parent screen's loaded state. The requirement that says who supplies the data, and the Code shape line of calls this surface must not make, record the drop. When that drop changes what Requirements say, stop and name `/run-requirements`. Do not edit Requirements here.
- **Terminology:** a server default applied on create/enable is a **server default on the request**, not a client payload, validation mode, or type enum; validation is enforced per endpoint in `api-client`
- One validation story per resource; a parent publish/submit gate is a requirement the parent owns, not a second validation profile
- Separate API per resource when siblings already do (don't bundle into parent save without reason)

## Output rules
- **User-facing reply:** the **Run summary** in `.cursor/prompts/_registry-contract.md`. **Wrote** names the spec and three things to judge: the Summary paragraph, the layout frames, and the response fields this gate changed (or that the response matches the existing contract). **Assumed** lists linter warnings and any `Checked: no prior backend` line. **Next** is `/run-decompose` on this spec when the errors are fixed **and** the challenge pass did not stop.
- **Blocked:** unresolved `## Open Questions` bullets (quote the bullet) or this run's contract questions. Do not write Code shape while a contract cannot be named, or while a piece would change a contract it does not own.
- **Resolved:** write the design sections in the same turn (or immediately after the user answers). No second GO.
- **Challenge pass:** after `## Code shape` is on the file, dispatch a **fresh, non-fork** subagent with the spec (Requirements, Layout, Code shape, API `Checked:` lines) and none of this session's reasoning. **Wait for it.** Ask it to find a contract marked confirmed off a mock or fixture, a Layout frame whose state is not in `## States`, a Code shape member no requirement justifies, two contracts that cannot both hold, or a `Checked:` line that does not cite backend code you could re-read. Fix each finding in place when the edit is determined. When a finding needs a product decision: on a **Not split** spec, add a `## Open Questions` bullet and **stop**; on a **piece**, do not write `## Open Questions` and do not edit the parent — print the findings, ask the person in this session, and **stop** (they hand-edit the piece Requirements or the parent's Open Questions). Do not lint. Next is not `/run-decompose`. **Wrote** includes the finding count.
- **Lint:** run `python3 .cursor/skills/ears-consistency/scripts/ears_lint.py {{TARGET_SPEC_PATH}}` only after `## Code shape` is on the file **and** the challenge pass did not stop. Fix every error. List every warning in **Assumed** and finish. A warning does not block.
- Registry backfills follow `_phase-1-shared.md`
```
