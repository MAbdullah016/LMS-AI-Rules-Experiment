# QA scenarios (feature-check)

Derive the exam for **this task's change**: every user-observable behaviour the diff can break, highest cost first, nothing the diff cannot reach. `/feature-check` reads this file, then [scenario-rows.md](scenario-rows.md). Do not add a slash command. Do not write a product `qa-scenarios.md`.

Two disciplines, pulling against each other:

- **Complete** — every changed hunk is accounted for, either by a scenario or by an explicit "needs no QA" line. Nothing is silently dropped.
- **Relevant** — every scenario names the changed file(s) it exercises. A scenario that cannot name one is cut. The spec's requirements appear only where this diff implements them.

Work from the **net diff of this task's commit** (`{sha}^!`, resolved per [_task-loop-common.md](../../prompts/_task-loop-common.md) **Task commit**). If the SHA cannot be resolved, stop — do not use HEAD or the whole branch. Tests are listed, not walked, unless a test is the only evidence of a behaviour. Uncommitted work is not in scope.

## 1. Read the change, not the filenames

Open every changed file's diff. For each hunk: **what can a user see differently now?** If the answer is "nothing" (rename of a private name, a comment, an import reorder), it goes in the ledger, not the list.

Watch for a user-visible effect that is **not** where the file lives: a default, an error branch, a null/empty fallback, a changed sort, a widened type, a removed guard.

## 2. Trace each change to a surface this run can reach

Do not guess which screen a file belongs to — trace it. A scenario naming a screen the changed code does not render is worse than no scenario.

| changed | how to find the reachable surface |
|---|---|
| a `ui-*` or `*-frontend` component or template | grep the selector, route, or export across apps that import it |
| a shared UI package | **every consumer app** — grep importers; name each affected screen |
| an `api-client` module | every component or page that calls it; then those surfaces |
| an HTTP handler or route | grep clients for the path |
| a query or store write | the endpoints or loaders that call it, and who-sees-what when the registry `data-layer` topic names it |
| a user-visible string | every language the registry `frontend` topic carries, plus the missing-literal fallback |
| test-only, CI, lockfile, generated | **dev-only** — ledger, not a scenario |
| a dependency bump | whatever that dependency renders or performs, smoke-level only |

A shared module with no screen yet: the task's own Try surface, or `human` if none.

If the diff spans more than one layer role, grep consumers of the changed symbols; do not invent a screen.

## 3. Axes — only where the diff triggers one

Fire an axis only when its trigger is in **this** diff. Skip an axis the registry has no rule for, and note "no registry rule for {topic}". An axis without its trigger is padding; an axis omitted with its trigger is a gap.

| axis | trigger in the diff | what the row checks |
|---|---|---|
| Who-sees-what | a new or changed query, loader, or auth check | two callers with different rights; neither sees rows it shouldn't |
| Localisation | any user-visible string, new or moved | a non-default language, plus missing-literal fallback (registry `frontend`) |
| Accessibility | a new or changed interactive control | keyboard reach and operation, name a person hears, RTL when the registry names it |
| Long-running work | polling, a job, or a progress path | failure, drop and reconnect, navigating away |
| Licensing / permissions | gating code, a flag, a role check | each state — allowed and not |
| Data volume / emptiness | list rendering, paging, sorting, a new query | empty, one, and a realistically large set |
| Layout extremes | CSS that sizes, aligns, positions, scrolls or clips | the narrowest and widest realistic container; overflow the change claims to handle |
| Page context | code or CSS that needs a token, provider, or listener another part of the page supplies | the change on a page where that part is absent |

## 4. Prioritise by cost of escape

- **P0 — blocks the build.** The behaviour this task exists to deliver, on its primary path. Regressions in already-shipped behaviour served by shared code this diff touched. Silent or destructive failure.
- **P1 — must pass before the ticket check.** Alternate and error paths, permission variants, state transitions, boundaries this diff moved.
- **P2 — environment and edges.** The step-3 axes that fired, extreme data, cosmetic states.

A regression row outranks a new-feature row at equal likelihood. Automated coverage **annotates** a row (`unit`, `scenario`, or `none`); it does not remove it. A colocated unit test is not evidence the real app renders.

## 5. Completeness ledger

Every changed file appears exactly once in one of three places:

1. Covered by one or more scenario IDs.
2. **Needs no QA** — reason (test-only, comment, refactor with no behavioural delta).
3. **Cannot be tested as-is** — prerequisite (licence, device, dataset). That row is `human`. Use this heading in the tasks file, not "Cannot be tested without".

A file in none of the three means the diff was not understood. Go back to step 1.

## 6. Fresh-agent check of the list

Before writing the exam, dispatch a **fresh, non-fork** subagent with the diff and the finished list, and none of this session's reasoning. Ask only:

- a scenario the changed code **cannot** affect, and
- a changed hunk with a user-visible effect that **no** scenario reaches, and that the ledger did not excuse.

Skip this only for a handful of files in one package. **Wait for the answer.** If it does not come, write **not reviewed** under that task's `## Scenarios` heading. The reviewer may tighten an Expected or add rows; it may not drop an outcome the spec states.

## 7. Write the list, then sit the exam

Write or replace `## Scenarios` → `### {taskId}` in the tasks file ([_task-loop-common.md](../../prompts/_task-loop-common.md)). Then the saved screen script or API test **covers every `browser` or `api` row in P0 and P1**. A `human` row goes to `## Human verify`, not into the saved file. P2 rows that need a device, a second language pack, or a real account are `human` unless this run can set the state in page (resize, text direction) — those stay `browser`.

Keep **one scenario per distinct observable behaviour.** Do not split a row per input value unless the diff moved that boundary. Two files that share one surface merge into one row that cites both.
