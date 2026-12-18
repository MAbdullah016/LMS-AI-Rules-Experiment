# Context registry — start here

Read before any agent work. **Rules** files state norms; **In code** sections are filled during tasks (empty at bootstrap).

## Always first

1. `summary.md`
2. `terminology.md`
3. `registry-map.md` — resolve topic → file
4. `maintenance.md` — what to update on each commit

## By phase

| Phase | Read |
|-------|------|
| 0 ingest | `workflow.md` |
| 1 requirements / split / design | `workflow.md`, `data-layer.md`, `shared-types.md`, `frontend.md` when UI/API touched |
| 2 decompose | above + `data-model.md`, Stack config in `workflow.md` |
| 3–5 task | topics for packages in task meta + `testing.md` |
| 6 e2e | `testing.md`, Stack config `e2e_*` |

## Commands

See `workflow.md` § Delivery commands. Prompts live under `.cursor/prompts/`.

## Scratch

`docs/context-registry/tmp/` — throwaway agent notes; not normative.