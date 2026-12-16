# Screen inventory

| Ref | Name | Type | Route | Doc | Build # | Notes |
|-----|------|------|-------|-----|---------|--------|
| A-01 | Apply — Register | screen | `/apply/register` | [student/A-01-register.md](student/A-01-register.md) (draft: [drafts/student/A-01-register-draft.md](drafts/student/A-01-register-draft.md)) | 1 | Apply entry; design; mock API scope |
| A-02 | Apply — Eligibility | screen | `/apply/eligibility` | [student/A-02-eligibility.md](student/A-02-eligibility.md) (draft: [drafts/student/A-02-eligibility-draft.md](drafts/student/A-02-eligibility-draft.md)) | 2 | Design; mock consumer; pass → Create Password; not split |

Reconstruction authority: [docs/product/A-01-functional-reconstruction.md](../product/A-01-functional-reconstruction.md).

## Rules

- One canonical spec per screen under `docs/screens/{role}/` after Phase 1.
- Filename pattern: `{Ref}-{slug}.md` (e.g. `A-01-register.md`).
- New rows must match `docs/screens/_template.md` after Phase 1.
- Do not duplicate task detail from `docs/tasks/` — tasks link to specs, not vice versa as authority.