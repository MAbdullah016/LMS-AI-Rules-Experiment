# Phase 2 — Task Decomposition

Reusable prompt for any pruned screen spec. Invoked via `/run-decompose` or by pasting this prompt with the spec path attached. Replace placeholders before running.

| Placeholder | Example |
|-------------|---------|
| `{{SPEC_PATH}}` | `docs/screens/{role}/A-01b-example.md` |
| `{{TASKS_PATH}}` | *(optional)* `docs/tasks/{role}/A01b-tasks.md` — omit to derive from spec |

Derive: `{Ref}` + role from spec Metadata; `{RefKey}` = `{Ref}` without hyphens; `{{TASKS_PATH}}` = `docs/tasks/{role}/{RefKey}-tasks.md`; branch = `feat/{Ref}-{kebab-name}` from Metadata Name. Preflight: [_registry-contract.md](./_registry-contract.md).

---

## Prompt

```
# Phase 2 — Task Decomposition

## Role
Architect Agent. Slice the pruned spec into an ordered task list for autonomous micro-loops (Phases 3–5). Each task, when done, is one outcome a person can try, and its accept line names the contract that outcome reads or writes.
Package ownership follows **layer role** (`.cursor/prompts/_registry-contract.md` § Layer roles): `shared-types` (types only) → `api-client` (endpoints + validation) → `ui-*` → app routes (`*-frontend`). Role → real package names via Stack config `layers`. A task touches every package that one outcome needs.
Do not write product code. Do not rewrite the screen spec.

## Preflight
Follow `.cursor/prompts/_registry-contract.md` for `/run-decompose`: core registry files, Stack config, topic `data-model` when the spec adds or changes persisted storage or fixtures, topic files for packages in the spec's Metadata, pruned spec with `## Requirements` and `## Code shape`. Anything missing → **stop and report**; write nothing. A missing `data-model` file when the spec stores nothing new is a note, not a stop.

## Inputs (read in this order)
1. `docs/context-registry/index.md` — read order; rules + project context file list
2. Registry topic `data-model` — when the spec adds or changes persisted storage or fixtures, read both diagrams; extend the entity map for new storage, the fixture graph for new fixture keys (per `maintenance`); never add APIs/loaders to the entity map. No new storage and no file → note "no registry rule for data-model" and continue.
3. Project context files for packages in the target spec's **App / package** metadata
4. Rules from index as needed: topics `workflow`, `data-layer`, `shared-types`
5. Spec: `{{SPEC_PATH}}` — `## Requirements` (EARS) from `/run-requirements`, `## Summary` and `## Code shape` from `/run-design`; derive screen ref from Metadata. A piece keeps its parent's requirement IDs (`Split from:`).
6. **This screen in code** — grep/read routes, page files, and exports for the target ref (names from spec Metadata packages and registry **In code**); read `docs/tasks/{role}/*-tasks.md` for prior DAG tasks that already shipped slices of this screen
7. **Sibling features** — grep/read screens in the same flow; use for package layering hints only — **do not copy their task split** if this screen's code or registry already chose a different layout

## Scope rules
- **Authority:** pruned spec (`## Requirements`, `## Code shape`, `## Summary`, and the other structural sections) + registry beat Phase 1 analysis prose. `## Code shape` is the contract picture (packages and members, no source paths). This phase adds the tasks-file `## Code fit` (layer role, exists / extend / net-new, path) and does not redraw `## Code shape`. Read its marks as written: **★** is net-new, **◇** is an existing member this gate calls and does not change, **+** is a change to an existing member. A code-shape **+** is a task-file **~** extend of the file that already holds that member. Do not plan a new member for a **◇** call, and do not open a new file for a code-shape **+**. Do not copy a code-shape **+** onto a task as a new path.
- **Upstream:** requirements, split, and design are done; do not drift-check or rewrite the screen MD
- **Downstream:** Do not write tests or implementation (Phases 3–4)
- **Slice size:** each task is one outcome a person can try — a proof task, a caller task, or an action task (**Task kinds**)
- **Execution order:** tasks listed in run order; task N green with tasks 0..N-1 merged; no forward refs
- **Gates:** inferred per global defaults unless a task needs an extra command

## Blocking checks (stop if any fail)
1. `## Requirements` missing or no requirement IDs → stop; `/run-requirements` first. On a piece (`Split from:`), the IDs use the parent's ref key, not this file's ref. `## Code shape` missing → stop; `/run-design` first. A legacy `## Fit` does not count.
1b. `## Split` status is `Proposed` or `Creating`, or this file is a parent (`Status: Created`, a Pieces table, no `Split from:`) → stop. Design and tasks run on a piece, or on a spec whose status is `Not split`. A spec that already has `## Code shape` and no `## Split` was designed before this gate; continue.
2. Legacy sections (Purpose, User actions, Behavioral contract, a draft `Open questions` heading that is not `## Open Questions`) → stop; `/run-requirements`. `## Legacy behaviour`, `## States`, and `## Open Questions` stay on the spec. An `## Open Questions` bullet other than `- None.` without `**Answered:**` → stop; `/run-requirements`. A piece reads Legacy, States, Context, and Open Questions from the parent.
3. Spec APIs/types absent from registry **and** code → the proof task backfills that full shape together with the surface that shows one result. A task a person cannot try is folded into that task
4. Task would violate a SHALL NOT requirement → flag and pause
5. **Existing implementation audit not done** — no grep of target routes/pages/tests and no **exists** column with file paths in layer inventory → stop; complete audit before slicing
6. Task proposes **`+` route or `+` page container** when registry **In code** or code already has that route/container for this ref → revise to **`~` extend** (or omit task); cite what exists and what is net-new
7. Task proposes **`+` component/dialog** when an existing export in the same package already covers the same UX (same fields, actions, or spec "same pattern as …") → revise to **`~` extend** that file (add `mode`, props, or variants); grep sibling screens in the flow, not only the target ref
8. Task ships **2+ `+` components** with non-trivial logic but lists only **one** test file and no colocated test per component → add the missing test files on that same task. Do not split the outcome apart
9. Task adds **`+` composed response fixture** (a joined/view-model blob) when the planned loader composes from sibling loaders / existing fixtures → revise: extend canonical fixtures only; list composed output under `api-client`, not `mock-data` (registry `data-layer` topic: fixture rules)
10. The proof task's accept phrases describe a narrower shape than the pruned spec, or a distinct success body has no named response type on that task (the type is in § API contracts; the one example is in § Mock data when that section exists), or the API table names a response type the API contracts block does not define → revise the proof task (registry `shared-types` topic: complete resource landing)
11. Task meta or header says only "mirror {Sibling}" (or equivalent) for a flow without naming the **extend target** + config, or a spec distinguisher → revise per [LAYERING.md](../../docs/LAYERING.md) § Feature orchestration
12. Registry has no rule for a topic this decomposition depends on (e.g. fixtures, response types) → note "no registry rule for {topic}" in the analysis; do not invent one

## Task
1. **Data model delta** — per diagram: entity map (new storage or "no change") + fixture graph (new keys or "no change"); summary for analysis only
2. **Pattern match** — Where do this screen's files sit across `shared-types` → `mock-data` → `ui-*` → `*-frontend`? Cite registry + **actual file paths**. This places files. The task cut is **Task kinds**. Note sibling patterns only when explaining a deliberate difference.
3. **Layer inventory** — per package: **exists** (path + shipped-in task if partial) vs **net-new** vs **extend**; flag prior DAG tasks (`deps ← {RefKey}-4`) instead of re-planning shipped work; list reusable `ui-*` components from sibling screens when EARS imply shared UX. For network I/O or wire parsing, list shared **transport** and **wire-parse** modules (**exists** | **extend** | **net-new** + paths) per [LAYERING.md](../../docs/LAYERING.md) § Second caller. For each flow shared with a shipped sibling, grep **orchestration** (not only UI) and classify it **extend** (default: extend the shared orchestrator with config) | **extract** (second consumer, no shared orchestrator yet) | **parallel** (spec distinguishes behavior beyond naming/labels) per [LAYERING.md](../../docs/LAYERING.md) § Feature orchestration. A shared procedure uses the shared-procedure test in that section. The extend | extract | parallel label is for the whole flow. This inventory is what `## Code fit` shows. Prior-task deps stay on the task meta lines. Do not also paste the inventory as a table in the tasks file.
4. **Ordered slices** — for each new persisted fact: one proof task, then one caller task for each later writer a person can try, then one action task per further action. A writer that changes nothing a person can try stays in the proof task. Derived feature branch; prefer **extend** tasks over duplicate scaffold tasks. Do not merge two actions to keep a count in range
5. **Task lines** — compact schema below; every EARS ID in exactly one task's `covers`

## Global defaults (do not repeat per task)
- **Gates:** for each package touched: Stack config `unit_test` for **every** meta `tests` file, then `typecheck`; list explicitly only when extra commands needed
- **Registry:** append to matching project context file in `docs/context-registry/` on commit (registry `workflow` / `maintenance` topics)
- **Failure:** block node after 3 retries · keep changes · human resolves (REVIEW BLOCKED report)
- **Mode:** per package, from Stack config `modes`. Omit `mode:` on the meta line. Look up each package named in the header. A missing `modes` key or a named package with no mapping → infer per `_registry-contract.md` when the package matches a role pattern there, and name it in the run summary. A package that matches none of those patterns → stop and ask. Do not invent a mode. A legacy meta `mode:` applies only when the header names one package; when the header names more than one, ignore `mode:` and look up each package. A legacy `[red]` token is ignored.

## Task schema
IDs: `{RefKey}-N` where `{RefKey}` = screen ref without hyphens (e.g. `A01b-0`). Listed in execution order. Checkbox + header on one line; meta line below; third line required.

~~~~
- [ ] ### A01b-0 — shared-types + api-client + *-frontend: {what ships}
R-A01b-01,15,31 · + `path/new.ts` (shared-types) ~ `path/existing.ts` (api-client) ~ `page.ts` (*-frontend) · tests `file.test.ts` (api-client), `page.test.ts` (*-frontend) · scopers `testing/foo-queries.ts`
Try: {the one action}. See: {the one result}. Contract: {the stored shape or named response this outcome uses}.
~~~~

All tasks start `- [ ]`. The parent flips the checkbox to `- [x]` when it commits a DONE review. The reviewer does not. `/run-task` picks the first unchecked task.

Meta line tokens (middle dot ` · ` separated):
- **covers** — `R-{RefKey}-##` comma-separated (required)
- **mode** — omit. Each package named in the header is looked up in Stack config `modes`. A legacy task whose header names one package may still carry `mode: tdd` or `mode: ui`
- **artifacts** — `+` create · `~` modify; paths relative to package root. When the header names more than one package, tag each path with its package in parentheses
- **tests** — comma-separated test files (required). When the header names more than one package, tag each file with its package in parentheses. An untagged test file on such a task → tag it from the package that owns that path, and name the assumption in the run summary. Legacy singular `test` = one file. A legacy `[red]` token is ignored.
- **scopers** — only when adding or extending the package's scoper/query helpers
- **gates** — only when non-default (prefix `gates:`)
- **deps** — only when task depends on something other than N-1 (prefix `← {RefKey}-1`)
- **interprets** — optional; shared-types name when the task adds or extends UI rule logic. Phase 2: if a prior task already has an interpreter module for that type, prefer **`~` extend** that path over new component-local rules (registry `frontend` topic: domain interpreters). Thin host-backed shells (Stack config `thin_host_shell: yes`): see [_thin-host-shell.md](./_thin-host-shell.md); native-bridge-only slices must not list shell/UI artifacts unless the slice explicitly rewires the shell.

**Test planning (required with artifacts):**
- Each **`+` component** with validation, modes, or async callbacks → colocated test file listed in **tests**
- **`~` extend** a component that already has tests → list that test file in **tests** (BUILD migrates/extends cases; do not leave tests on a deleted file)
- **Integration / page test** (optional extra) — list alongside unit files when panels are composed; never the only file when multiple `+` components ship
- **Multi-mode** (`create` | `edit`, `draft` | `published`, etc.) — note modes on the third line; each mode needs ≥1 test somewhere in **tests**
- **Shell breadcrumb integrity** (trail + active nav) belongs in the app-container task's unit tests per the registry `testing` topic. The E2E breadcrumb bullet covers the landmark a person follows

Header: `- [ ] ### {RefKey}-N — {packages}: {what ships}` — checkbox + every package this outcome touches, joined with ` + `, + outcome; no separate delivers line.

**Header verbs:** use **extend** / **wire** when modifying an existing route, page, panel, or shared component; use **add** only for paths with no current file. A task that only completes a partial shell is `extend … page`, not `add … container`. When spec says "same pattern as …" or defines a shared mode/variant type, plan **`~` extend** on the existing component — not a parallel `+` file.

## Task kinds
Each task is one of these.

1. **Proof task** — the first outcome a person can try for a persisted fact. It owns the full shape from the pruned spec (what is stored, what is not): core, resource-with-id, write input, a named response type per distinct success body (the type lives in § API contracts; the one example lives in § Mock data when that section exists; the API table names that type and does not repeat the body; a wrapper that only composes existing types still gets a named export), and server-default constants when the spec defines them. No validation or runtime logic in `shared-types`. It includes the one writer that this action needs, and the smallest existing or new screen surface that shows one result of that action, in however many packages that takes. Validation for that writer stays in `api-client`; canonical fixture rows extend in place (no composed response blob). The third line names what to try, what to see, and that full shape as the contract. It must not name a narrower model to be widened later.
2. **Caller task** — a later writer of a fact a proof task already shipped, and only when that writer changes what a person can try. It calls the existing function and extends the surface that already shows the fact, so the person can try this writer and see its result. It adds no type, saved key or field, or public function, and no new screen. The third line names what to try, what to see, and that existing function as the contract.
3. **Action task** — one more action a person can try on a surface that already exists (a second control on the same header). It includes every package that action needs. It does not introduce a second model for the same fact. The third line names what to try, what to see, and the contract that action already uses.

- Each task is one outcome a person can try, in the packages that outcome needs. Keep the stored shape, the writer, and the surface that shows the result on the same task only when they are one action. A types-only slice and a writer with nothing a person can see stay on that action's task. Do not add the rest of the screen's states to that task.
- Every visible state named in `## Layout` is the See of the one task whose Try line reaches it. A visible state that no Try line reaches is one bullet under `## States not reached`, with the reason. A visible state on neither list stops the write. Layout with no visible states omits that section.
- A task a person cannot try is folded into the task that makes that code tryable. Server calls for that outcome stay in that task. Shared transport, parse, and procedures follow [LAYERING.md](../../docs/LAYERING.md) § Second caller and **Legal shape**. Do not ship an invisible model task and a later "widen the model" task. Do not add a task that only moves code.
- A later writer that changes what a person can try is its own caller task. A writer that changes nothing a person can try stays in the proof task.
- Extend the surface that already shows the fact. Do not add a new screen to make a writer clickable. A native-bridge-only slice is tried through the host outcome the spec names ([_thin-host-shell.md](./_thin-host-shell.md)) and does not add a screen.
- Split only when a second outcome would enter the same task: a second writer a person can try, or a second action. Package count does not split a task. Test-file count does not split a task.
- The proof task carries the fact and the one result together. A caller task carries its own result on the existing surface.
- Do not merge two actions to keep the task count in a range. One outcome per task.

## Ordering rules
- **Existing route:** when the route and container already exist, the proof task extends them. Do not add a separate route task.
- **Integration last:** cross-screen wiring after the proof tasks it needs. If a prior DAG task already shipped that integration, assign remaining EARS to **extend** with `deps ← …`. Do not recreate the integration task.

## Slicing (apply in order)
1. **Extend-first** — grep target screen ref; if route/page/tests exist (even partial), default to **~ extend** tasks; never plan parallel `+ page` + `+ container` for the same ref. Same for transport and wire-parse: grep before **net-new** I/O or parse helpers ([LAYERING.md](../../docs/LAYERING.md) § Second caller)
1b. **Shared UI across screens** — grep flows cited in EARS ("same pattern as …", cross-screen refs); if a dialog/panel/form already exists in `ui-*`, default to **~ extend** it (e.g. `mode: "create" | "edit"`) rather than `+` a near-duplicate file
2. **This screen's boundaries** — registry **In code** + grep beat sibling decomposition templates (registry `frontend` topic: page ownership)
3. Never put validation in `shared-types` — `api-client` owns server rules
4. Cut each task with **Task kinds**. Extend-first (steps 1–1b) still decides `~` vs `+`.

## Fit decisions (stop without writing the tasks file)
Stop and ask only when one of these is true. Do not write `{{TASKS_PATH}}` yet.
1. A layer role this screen needs has no package yet.
2. The second caller would add a shared transport or wire-parse module that does not exist yet — [LAYERING.md](../../docs/LAYERING.md) § Second caller. Stop for that task.
3. The slice would introduce a second model for a fact the spec or an existing type already stores.
4. Spec `## Summary` or `## Code shape` disagrees with the parent: the spec says the parent supplies the data and the parent code does not hold it, or a read's fields are already on the parent.
5. A flow shared with a shipped sibling is classified **extract** or **parallel** (see layer inventory; **extend** is the default and does not stop). A shared-procedure match does not stop ([LAYERING.md](../../docs/LAYERING.md) § Feature orchestration). Present a short table: `| flow | sibling file:line | recommendation | why |`, recommending **extract** unless the spec distinguishes behavior beyond naming/labels. **Parallel** only on an explicit human yes — never inferred; record it as a few lines in the matching project context file (not the spec). Any other answer means **extract**: the task that adds the second caller holds the one shared orchestrator ([LAYERING.md](../../docs/LAYERING.md) § Second caller).

Any other fit note belongs in `## Code fit`. Do not stop for it.

Decisions 1–3 and 5 are code shape. When the user answers, record the design-final line if it is not already there, then write the tasks file in that turn. Record that line from **Design final** (a matching layout does not wait for a separate yes). If the answer adds a package, or a resource more than one screen will share, append a few lines to the matching project context file, or to the `data-model` topic when it is new storage. Do not create a separate architecture document. If the answer changes what is stored or what is read, do not write tasks and do not edit the spec — re-run `/run-requirements` (then `/run-split` if that decision was cleared). If it changes only `## Summary` or `## Code shape`, re-run `/run-design`.

Decision 4 means the spec is wrong. Do not write tasks. Re-run `/run-design`. When the disagreement is what the requirements say is stored or read, re-run `/run-requirements` instead.

## Design final
Read `## Layout` before writing the tasks file.

- Layout is the one line that there are no visible states → write `**Design final:** no layout` and continue. Do not ask.
- The tasks file already has `**Design final:**` and the user has not said the layout changed → keep that line and continue.
- Each frame uses a name from `## States`, and each frame cites requirements that exist → write `**Design final:** {Ref} matches the requirements` and continue. Do not ask.
- A frame the requirements do not justify, a required visible state with no frame, or Layout contradicting `## Summary` → stop and ask. Do not write the tasks file. Do not edit the spec.

## Output (`{{TASKS_PATH}}` — write in the same turn; derive path if not provided)

~~~~markdown
# {Ref} — Tasks

**Design final:** {Ref} matches the requirements
**Branch:** {derived branch} · **Spec:** {{SPEC_PATH}}

## Code fit

~~~mermaid
flowchart LR
  types["shared-types · extend · {resource}.ts"]
  api["api-client · extend · {resource}.ts"]
  app["*-frontend · extend · {resource}-page.ts"]
  types --> api --> app
~~~

## Tasks

- [ ] ### {RefKey}-0 — shared-types + api-client + *-frontend: one action stores {resource} and the page shows one result
R-{RefKey}-01,15 · + `{resource}.ts` (shared-types) + `{resource}.ts` (api-client) ~ `{resource}-page.ts` (*-frontend) · tests `{resource}.test.ts` (api-client), `{resource}-page.test.ts` (*-frontend)
Try: the one action. See: one result on the page. Contract: full {resource} shape from the spec (what is stored, what is not).

- [ ] ### {RefKey}-1 — api-client + *-frontend: a second save of {resource} on the same page
R-{RefKey}-03 · ~ `{resource}.ts` (api-client) ~ `{resource}-page.ts` (*-frontend) · tests `{resource}.test.ts` (api-client), `{resource}-page.test.ts` (*-frontend)
Try: the second save. See: that result on the same page. Contract: the existing function; no new type, saved key, or public function.

- [ ] ### {RefKey}-2 — *-frontend: another control on the same page
R-{RefKey}-07 · ~ `{resource}-page.ts` · tests `{resource}-page.test.ts`
Try: the other action. See: its result on the same page. Contract: the contract that action already uses.

## E2E deferrals

- Do the one action; the page shows one result of {resource}
- Do the second save on the same page; the page shows that result
- Do the other action on the same page; the page shows its result
- Narrow + wide viewports — layout reflows without horizontal overflow *(only when spec Layout has a **Responsive** section)*
- Shell breadcrumb trail on nested route — parent crumb links back; leaf shows scope *(when the route nests under a nav item)*
~~~~

## Output rules
- Extend `data-model` during analysis when delta applies (entity map or fixture graph per `maintenance`); report **Data model delta** either way
- Analysis first (data model delta + pattern match + layer inventory), then **Design final**, then **write `{{TASKS_PATH}}` in the same turn** when blocking checks pass, the design line is recorded, and no **Fit decision** applies
- The tasks file records the layer inventory only as `## Code fit` (one diagram, before `## Tasks`). Nodes are only layer roles this screen touches. Each label is `{role} · {exists|extend|net-new} · {path}` and omits the path when the node is net-new. Do not add a second diagram, a prose order section, or this instruction under the diagram. Checkbox order is execution order.
- If blocking checks fail, or a **Fit decision** applies, stop **without** writing the tasks file; list blockers or questions only
- If the user explicitly asked for analysis-only, or replies **REVISE** on the decomposition, do not write or overwrite the tasks file until they confirm
- Every task: **covers** + **tests** (one or more files) + a third line (`Try`, `See`, `Contract`); full EARS coverage, no orphan IDs. A task a person cannot try is not written. Every visible Layout state is some task's See, or a `## States not reached` bullet
- `## E2E deferrals`: bulleted imperative flows only — no prose paragraph. One bullet per task for the outcome a person tries, written in the same edit as that task. Also add the viewport bullet when spec Layout has a **Responsive** section, and the breadcrumb bullet when the route nests under a nav item. `/run-e2e` maps every bullet; none is dropped silently ([_task-loop-common.md](./_task-loop-common.md))
- Close with the **Run summary** in `.cursor/prompts/_registry-contract.md`. **Wrote** names `{{TASKS_PATH}}` and the task count. **Next** is `/run-task` on this spec and that tasks file. After the file is written, do not ask for a further GO when there were no open questions and no fit decision.
```
