# Maintenance

## On every code commit (agent)

1. Read `index.md` read order for the phase you are in.
2. **Append** to the relevant registry **Rules** file when you learn a durable convention (one bullet, minimal).
3. **Project context (`## In code`)** — append only for packages you touched; consolidate when a screen ships.

## When a screen ships

- Merge scattered **In code** bullets into stable Rules where they repeat.
- Add `Shipped:` / `Review focus:` / `Human look:` lines to the screen spec per phase prompts.
- Propose registry edits in task/feature-check **Registry updates**; human accepts.

## New package or app

- Add row to `docs/product/roles-and-packages.md`.
- Add **In code** stub file under `docs/context-registry/` only when the package exists.
- Update `workflow.md` `modes` / `layers` if the role pattern is new.

## Do not

- Duplicate `.cursor` content into `docs/prompts/`.
- Treat `docs/context-registry/tmp/` as source of truth.