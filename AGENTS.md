# Agent entry (LMS Management Platform)

- **Start here:** Read [docs/context-registry/index.md](docs/context-registry/index.md) before any work (seed: `summary.md`, `terminology.md`, `registry-map.md`); follow read order and [maintenance.md](docs/context-registry/maintenance.md) on every code commit — append during tasks, consolidate when a screen ships; no user prompt needed.

- Be brief, use as few words as possible and avoid redundancy.

- **Cursor workflow** (commands, phase prompts, skills) lives in the shared [ai-rules](https://github.com/khobabc/ai-rules) bundle: `.cursor` → `ai-rules/dotcursor`. Run **`/adopt-ai-rules`** to migrate or bump; see [ADOPTION.md](https://github.com/khobabc/ai-rules/blob/main/docs/ADOPTION.md).

- **Dual track:** Angular + Node mock API (default dev) and Django `apps/backend/` — see `docs/product/constraints.md`. Users module: `docs/architecture/users-architecture.md`.
- `docs/WALKTHROUGH.md` is orientation only until ingested. `docs/tasks/**` is delivery status, not normative Rules.