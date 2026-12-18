# Agent entry

- **Start here:** Read [docs/context-registry/index.md](docs/context-registry/index.md) before any work (seed: `summary.md`, `terminology.md`, `registry-map.md`); follow read order and [maintenance.md](docs/context-registry/maintenance.md) on every code commit — append during tasks, consolidate when a screen ships; no user prompt needed.

- Be brief, use as few words as possible and avoid redundancy.

- **Cursor workflow** (commands, phase prompts, skills) lives in the shared [ai-rules](https://github.com/khobabc/ai-rules) bundle: `.cursor` → `ai-rules/dotcursor`. Run **`/adopt-ai-rules`** to migrate or bump; see [ADOPTION.md](https://github.com/khobabc/ai-rules/blob/main/docs/ADOPTION.md).

## Product guardrails

- **Monorepo:** Angular workspace — `student-portal`, `admin-portal`, `instructor-portal`, `shared/`. Path aliases: `@lms/*`.
- **Dev API:** `npm run mock-api` (scripts/mock-server.ts + `backend/*.json`); not standing normative spec — use registry + tasks for agent truth.
- **E2E:** Playwright under `apps/e2e` not wired yet — see `testing.md` before `/run-e2e`.