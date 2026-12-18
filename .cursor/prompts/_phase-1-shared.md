# Phase 1 — shared rules

Included by `/run-requirements` and `/run-design`. Not a command.

## Registry maintenance

Project context = code summaries so agents avoid re-grepping. Organized by **code scope** (package or app), not by screen ref.

If project context is missing facts the target needs:

1. Grep/read code scoped to the relevant package or app
2. Append to the matching project context file (see template below)
3. Update `docs/context-registry/index.md` and `registry-map.md` only when adding a new project context file; add domain terms to `terminology.md` when introduced
4. Report under **Registry fact-check**: what was missing, what you inferred, confidence (high | medium | low)

Do not document the target screen's unbuilt work in the registry.

## Screen template skeleton

If `docs/screens/_template.md` has no `## Code shape`, no `## Legacy behaviour`, or no `## States`, or still puts `## Fit` and EARS category headings in the pruned shape, replace that skeleton in the same turn, before editing the spec. Shape only — no screen facts. Order: Metadata, Context, Legacy behaviour, States, Summary, Layout, Code shape, Requirements, Open Questions, Navigation, API contracts; Mock data only when that screen has fixtures or an example. `## Split` is not part of the blank template. Phase 0 drafts stay lighter: no Summary, no Code shape. They include Context (spoken checklist) and a draft `Open questions` heading; `/run-requirements` replaces that heading with `## Open Questions`.

## Registry update template

Append to an existing project context file (the one covering the package or app). Create a new file only when a package has no file yet.

```markdown
## {Feature area — plain language, not screen ref}

**Packages:** {packages touched}
**Types:** {TypeName}, {TypeNameWriteInput}
**Exports:** {ComponentName}, {validateThing}
**Behavior:** {one line: props / wiring / what is and is not in the save body}
**Validation:** {validator} — {rule summary}
**Fixtures:** {fixtureName}
**Updated:** {date or commit}
```

`index.md` lists project context files and the code scope each covers — no screen-ref links, no build-order table.
