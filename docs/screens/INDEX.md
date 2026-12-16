# Screen inventory

| Ref | Role | Spec path | Status |
|-----|------|-----------|--------|
| *(empty — add rows after Phase 0 ingest)* | | | |

## Rules

- One canonical spec per screen under `docs/screens/{role}/`.
- Filename pattern: `{Ref}-{slug}.md` (e.g. `A-01-register.md`).
- New rows must match `docs/screens/_template.md` after Phase 1.
- Do not duplicate task detail from `docs/tasks/` — tasks link to specs, not vice versa as authority.