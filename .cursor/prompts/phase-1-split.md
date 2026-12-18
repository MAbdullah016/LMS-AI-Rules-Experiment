# Phase 1 — Split

Reusable prompt for any screen spec that already has `## Requirements`. Invoked via `/run-split`. Replace placeholders before running.

| Placeholder | Example |
|-------------|---------|
| `{{TARGET_SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TARGET_SPEC_REF}}` | `A-01b`; `{RefKey}` = ref without hyphens (`A01b`) |

Preflight: [_registry-contract.md](./_registry-contract.md).

---

## Prompt

```
# Phase 1 — Split

## Role
Decide whether this spec is one shippable behaviour or several, and record that decision before anyone writes a design. One coherent behaviour is written as `Not split` in that turn. Do not ask. A real split asks in this session. Nothing is split into pieces until they say so.
Do not write product code. Do not write Summary, Layout, Code shape, Navigation, Mock data, or API contracts. Do not create tracker issues. Do not lint.

## Preflight
Follow `.cursor/prompts/_registry-contract.md` for `/run-split`: core registry files, `docs/screens/_template.md`, `docs/screens/INDEX.md`, target spec. Anything missing → **stop and report**; write nothing.

## Gate
Read {{TARGET_SPEC_PATH}}.

- No `## Requirements`, or no `R-{RefKey}-##` IDs → stop. `/run-requirements` runs first.
- An `## Open Questions` bullet other than `- None.` without `**Answered:**` → stop. `/run-requirements` runs first.
- A legacy row in `## Legacy behaviour` is on neither `Covered:` nor `Out of scope:` → stop. That row is still an open question.
- `Split from:` is present → stop. This spec is already a piece. To split differently, re-split the parent.
- `## Code shape` is present and `## Split` is absent → the spec was designed before this gate. When it is one coherent behaviour, write `Status: Not split` and the reason `Design is already on this file`. Do not delete the design sections. **Next** is `/run-decompose` on this spec. When the checks say it is several pieces, ask before deleting those sections. Do not delete them unless the user chooses that in this session.
- `## Split` already exists — act on its `Status:` line. Do not re-derive a `Created`, `Not split`, or `Creating` decision:
  - `Created` → stop and print its Pieces table. Design runs on a piece, not on this parent.
  - `Not split` → stop. The earlier run already decided. Next is `/run-design` on this spec. To reconsider, the user deletes `## Split` and re-runs.
  - `Proposed` and the section is `## Not split because` → set `Status: Not split` and finish. **Next** is `/run-design` on this spec.
  - `Proposed` with a pieces table → the user may have edited it. Run "Check the proposal" on the section as it is now, then "Confirm". Do not re-derive the split.
  - `Creating` → a previous run stopped partway. Go to "Resume".

Read code only to settle whether two requirements touch the same endpoint, type, or table. Do not re-audit the screen.

## Decide the split
A piece is worth its own spec only if **all** of these hold:

- **Own requirements.** It owns at least one requirement outright.
- **Own pass/fail.** It can be verified without any later piece existing.
- **Own merge, and the default branch stays releasable.** Once it is merged and the later pieces are not, the product still works. A half-built user-facing flow on the default branch means the pieces are not separable. Merge them, or say in the proposal how the earlier piece stays hidden until the later one lands.
- **Worth the ceremony.** Every piece pays for its own design, decomposition, build, and verify. A piece that is a single small change is merged into its neighbour.

Then:

- **Every parent requirement goes to exactly one piece**, or is marked out of scope with a reason. When one requirement is really two behaviours that land in different pieces, keep the original ID on one part and give the other part the next free `R-{RefKey}-##`. Write each part's EARS text under `## Split requirements`. Never assign one requirement to two pieces. Do not invent an ID suffix; IDs stay `R-{RefKey}-##`.
- **Shared contracts get one owner.** List every endpoint, boundary or persisted type, table or column, and literal that more than one piece reads or changes. The owner is the earliest piece in the order that needs it; only the owner designs it. **Every piece that uses a contract lists its owner in `After`.** A piece that would have to change a contract another piece owns means the boundary is wrong. Move the requirement, or merge the pieces.
- **States are divided too.** Each state name in `## States` goes to the one piece whose requirements use it. A spec whose States section is `None.` gives every piece `None`. A piece with no visible state still lists the non-visible state names it owns, or `None` when it owns none.
- **Order follows dependencies.** Piece B comes after A when B needs A's contract or code. Write the reason on each dependency. Pieces with no dependency between them have no order constraint.
- **One piece is a valid outcome.** If the honest answer is that the spec is one coherent behaviour, write `Status: Not split` and `## Not split because` in this turn. Do not ask. **Next** is `/run-design` on this spec.

## Write the proposal
Write `## Split` on the parent. The `Status:` line holds exactly one of `Proposed`, `Creating`, `Created`, `Not split`.

On a fresh run that proposes pieces, set `Status: Proposed` before asking. A one-behaviour outcome is written as `Not split` directly (see **Decide the split**).

When proposing pieces:

~~~markdown
## Split

Status: Proposed

## Pieces

| # | Ref | Spec | Title | Requirements | States | After | Why separable |
|---|-----|------|-------|--------------|--------|-------|---------------|
| 1 | — | — | {short imperative title} | R-{RefKey}-01, R-{RefKey}-02 | {state names, or None} | — | {one line} |
| 2 | — | — | … | R-{RefKey}-03 | … | 1 (needs its {contract}) | {one line} |

## Coverage

| Parent requirement | Piece |
|---|---|
| R-{RefKey}-01 | 1 |
| R-{RefKey}-04 | split: R-{RefKey}-04 → 1, R-{RefKey}-14 → 2 |
| R-{RefKey}-09 | out of scope — {reason} |

## Split requirements

- **R-{RefKey}-14** WHEN …, the system SHALL …

## Shared contracts

| Contract | Owner | Also used by |
|---|---|---|
| `{METHOD} {path}` | 1 | 2 |
~~~

Omit `## Split requirements` when no requirement was divided. In the `Ref` and `Spec` columns, `—` means the piece spec does not exist yet.

When the outcome is no split, omit the tables. The section is `Status: Not split` and `## Not split because` with one paragraph. Do not leave it at `Proposed`.

## Check the proposal
Before asking, and again on every resume from `Proposed`, check `## Split` against `## Requirements` and `## States`:

- every parent requirement appears in Coverage exactly once, and Coverage names no requirement the parent does not have;
- every piece owns at least one requirement, and its Requirements cell matches Coverage;
- every divided requirement has text under `## Split requirements`, and that text uses the next free ID;
- every contract's owner is the earliest piece that uses it, and every piece under "Also used by" has the owner in its `After`;
- every `After` entry names an existing piece, and `After` has no cycles;
- every state name appears in exactly one piece's States cell, unless `## States` is `None.`

On any mismatch, stop and list each one. Do not fix the user's edit silently. A proposal this run just wrote is fixed before asking, until the checks pass.

## Confirm
**No piece spec is written without the user's explicit choice in this session.** Print the judgment, then ask and wait.

When the proposal is pieces, put the count and titles in the question:

- **Write the piece specs** — create one requirements-only spec per piece, then the INDEX rows.
- **Edit first** — stop. The user edits `## Split` and re-runs `/run-split`, which checks the edit and asks again.
- **Don't split** — set `Status: Not split`, replace the tables with one reason, stop. Next is `/run-design` on this spec.

A one-behaviour outcome is already `Not split`. Do not ask **Keep as one spec**.

With nobody in the session to answer a pieces proposal, stop at `Proposed`. An unattended run never writes piece specs.

## Create
1. Where Coverage says `split:`, replace that parent requirement with the part texts so the parent's `## Requirements` matches Coverage. Keep every undivided line word for word.
2. Set `Status: Creating` before the first piece file.
3. For each piece in order, write `docs/screens/{role}/{Ref}{n}-{slug}.md`. `{n}` is the piece number appended to the parent ref with no extra hyphen (`A-01b` → `A-01b1`). `{slug}` is a short kebab from the title. If that ref is already in `INDEX.md`, stop and ask. The file holds:
   - Metadata copied from the parent, with this piece's Ref and Name. Role, App / package, and Type stay. Route stays when this piece owns the same route; otherwise `TBD`.
   - `## Split` with `Status: Created`, `Split from: {parent ref} — {parent path}`, `Order: {n} of {N}; after {refs, or none}`, and `States: {the States cell}`.
   - `## Requirements` — each group this piece owns a requirement from, in the parent's order. Copy the group heading, the requirement lines Coverage assigns here, and each `Example:` line under those requirements, word for word from the parent or from `## Split requirements`, **keeping those IDs** (gaps are expected). Copy the group summary with them. When this piece takes every requirement in the group, copy that summary word for word. When it takes only some, rewrite the summary so it covers only those: one or two plain sentences, no number, not an EARS sentence, and no behaviour those requirements do not state. Leave the requirement lines and the `Example:` lines unchanged. Omit a group this piece has no requirement from.
   - No Legacy behaviour, no States table, no design sections. Those stay on the parent. Shared contracts stay in the parent's `## Split`.
   Write this piece's ref and path into its row of the parent's Pieces table **immediately**, before the next piece.
4. Update `docs/screens/INDEX.md`. The parent row stays and notes that it was split and is not designed. Insert one row per piece, in `After` order, and shift later build-order numbers so the sequence still increases. A piece starts once every piece in its `After` is merged.
5. Set the parent's `Status: Created`. Add a line under the status: `Split into: {refs}`.

Any write that fails → stop. Leave `Status: Creating`, report which rows have refs and files, and do not retry silently.

## Resume
Print what `## Split` says is done and what is not. Ask again: finish the remaining piece files, or stop here. The earlier confirmation was in another session. With nobody to ask, stop. On finish, carry on with "Create", acting only on rows whose Ref cell is still `—`. Do not offer `Not split` here. Some piece specs already exist; abandoning the split means the user deletes those files first, then this section.

## Stop
Print the outcome and the next command.

- **Not split** — `/run-design` on this spec. Deleting `## Split` reopens the decision.
- **Created** — the pieces in order with their refs, and `/run-design` on the first piece (no `After`, then the lowest number). The parent gets no design and no tasks. Requirements marked out of scope in Coverage are dropped, not deferred, unless someone files them on their own spec.
```
