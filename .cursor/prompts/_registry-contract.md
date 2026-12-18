# Registry contract & preflight

What every `/run-*` step expects from the **product repo**, and what the agent does when it is missing. ai-rules ships no product conventions — they come from `docs/context-registry/`. If they are not there, the agent stops; it never falls back to memory or to another product's habits.

Included by: all `/run-*` commands and every phase prompt.

---

## Rule: stop and report

Before any work, run the **preflight** for the step (table below). If anything required is missing or cannot be resolved:

1. **Stop.** Do not write files, start a build, or "proceed with sensible defaults". The recorded assumptions named after the preflight table (`modes`, `data-model` when nothing is stored) are the exception.
2. Print this report, then end the turn:

```
Preflight failed — {command}

| Need | Why | Expected | Found |
|------|-----|----------|-------|
| … | … | `docs/context-registry/…` | missing / unresolved / empty |

Fix: {author the file, bootstrap prompt for greenfield, `/adopt-ai-rules` for bundle link only, then re-run}
```

Put `/wire-e2e-preflight` in **Fix** only when the failed Need is Stack config `scenario_test`, `e2e_dir`, or `e2e_test`, or there is no E2E runner / Playwright. Do not add that skill for other missing files.

The same rule applies **mid-run**: if a file, section, or path a prompt tells you to read cannot be resolved (broken link, missing file), stop and name it. `.cursor` is a symlink into the product repo, so prompt-relative references resolve from the product repo root — if one does not resolve there, report it; do not guess its content.

A missing **section** inside an existing registry file is **not** a stop: skip that check and say "no registry rule for {topic}" in the output. Missing **files** and the **Stack config** are stops.

---

## Core files (required by every step)

Under `docs/context-registry/`: `index.md`, `summary.md`, `terminology.md`, `registry-map.md`, `maintenance.md`, `workflow.md`.

`registry-map.md` / `index.md` may rename or relocate topic files — resolve through them, not through the default names below.

## Stack config (required for decompose, task, feature-check, e2e)

`docs/context-registry/workflow.md` must contain a section **Stack config**. The keys are below. Prompts use the key names, never literal commands. `modes` may be absent: a missing entry is inferred when the package matches a role pattern, and that inference is named in the run summary. `dev_server` and `dev_smoke_port` are optional. A package that matches no role pattern stops the run.

| Key | Meaning | Example value |
|-----|---------|---------------|
| `scope` | Workspace package scope | `@acme` |
| `unit_test` | Run one test file in one package — placeholders `{pkg}`, `{file}` | `pnpm --filter {pkg} test -- {file}` |
| `typecheck` | Typecheck one package — `{pkg}` | `pnpm --filter {pkg} exec tsc --noEmit` |
| `app_test` | Full unit suite for one app — `{app}` | `pnpm --filter {app} test` |
| `e2e_test` | Feature E2E run for one app — `{app}` (needed by `/run-e2e`) | `pnpm --filter e2e test:e2e -- --project={app}` |
| `e2e_dir` | Where E2E specs and saved screen scripts live (needed by `/feature-check` when a task maps to `ui`, and by `/run-e2e`) | `apps/e2e` |
| `scenario_test` | Run one saved screen script — `{app}`, `{file}` (needed by `/feature-check` when a task maps to `ui`) | `pnpm --filter e2e exec playwright test --project={app} {file}` |
| `modes` | Package pattern → build mode (`tdd` \| `ui`) | `shared-types, api-client, mock-data → tdd; ui-*, *-frontend → ui` |
| `layers` | Role → package pattern for the dependency spine | see below |
| `thin_host_shell` | Optional. `yes` → [_thin-host-shell.md](./_thin-host-shell.md) applies to host-backed shell apps | `no` |
| `dev_server` | Optional. Start the dev server for agent dev smoke — `{pkg}` | `pnpm --filter {pkg} dev` |
| `dev_smoke_port` | Optional. Default port when the dev server log shows no other | `5173` |

Values above are **examples only**. The product decides; the agent reads.

`dev_server` and `dev_smoke_port` are **optional**. `/run-task` preflight does **not** require them (see [_task-loop-common.md](./_task-loop-common.md) **Dev smoke**).

**Deduce, then record.** When `/feature-check` needs a server already running and Stack config has no `dev_server`, that run deduces it from the repo itself — the package's own `dev` / `start` script, the workspace tool in use, and what the registry or README already say — then confirms it actually serves a page (and which port, from the log). On success it **adds** `dev_server` (and `dev_smoke_port` when the port is not the tool default) to Stack config in `workflow.md`, so later runs read it instead of re-deducing. `workflow.md` is a registry file: that run stages it in the feature-check commit. If nothing can be deduced or the server will not start, report `skipped — dev server not deducible: {reason}`; do not invent a command. A `scenario_test` command that starts its own server does not need this.

### Layer roles

Prompts talk about layers by **role name**. The default role names below are the vocabulary; `layers` maps each to the product's real package pattern (default: same name).

| Role | Default pattern | Owns |
|------|-----------------|------|
| `shared-types` | `shared-types` | Types and constants only; no runtime logic or validation |
| `api-client` | `api-client` | Endpoints / data access, server-side rules, validation |
| `mock-data` | `mock-data` | Canonical fixtures |
| `ui-*` | `ui-*` | Shared UI packages |
| `*-frontend` | `*-frontend` | App shells, routes, containers |

Order of dependency: `shared-types` → `api-client` / `mock-data` → `ui-*` → `*-frontend`.

If the product has no `layers` entry for a role a task touches and the default pattern matches no package, stop and report.

## Topics (registry Rules)

Prompts cite **topics**, not section titles. Resolve a topic to the registry file via `index.md` / `registry-map.md`; typical default file in the right-hand column.

| Topic | Typical file | Covers (examples of what the registry may define) |
|-------|--------------|--------------------------------------------------|
| `workflow` | `workflow.md` | Delivery flow, Stack config, command table |
| `testing` | `testing.md` | Test layers, scopers/query helpers, validator test bar, black-box surface, saved screen-script shape, E2E rules, regression gate, E2E deferrals + manual verify, shell breadcrumbs |
| `data-layer` | `data-layer.md` | Endpoint surface and shared store, fixture rules, response types, id generation, no duplicate contracts |
| `shared-types` | `shared-types.md` | Type conventions, complete resource landing |
| `data-model` | `data-model.md` | Entity map, fixture graph |
| `frontend` | `frontend.md` | Domain interpreters, dates, page ownership, escaping, presentation boundaries |
| `maintenance` | `maintenance.md` | What to append / consolidate / split on commit |
| `observability` | `observability.md` (optional) | Logging abstraction, levels, redaction, correlation |
| `dev-smoke` | section **Agent dev smoke** inside a file the registry picks (e.g. a design-system or `testing` file) — optional | Which tasks need a browser smoke (trigger paths), URLs, viewports, package for the dev server, the checklist, any manual/device checkpoint smoke does not replace |

A step needs a topic only when its work touches it (e.g. no `frontend` when the task does not touch a screen).

### Logging (resolve order)

When BUILD or REVIEW touches logging, async flows, or I/O boundaries:

1. **Registry first** — topic `observability` via `index.md` / `registry-map.md`. If the topic file or section exists, follow it.
2. **Fallback** — if there is no registry rule for logging (`observability` absent or empty), apply [OBSERVABILITY.md](../../docs/OBSERVABILITY.md) from the ai-rules bundle. Do not invent a second logging style or copy another product’s habits.

Missing the optional `observability` file is **not** a preflight stop.

---

## Preflight by command

| Command | Core files | Also required |
|---------|------------|---------------|
| `/run-ingest-spec` | yes | `docs/screens/_template.md`, `docs/screens/INDEX.md` |
| `/run-requirements` | yes | `_template.md`, `INDEX.md`; target spec |
| `/run-split` | yes | `_template.md`, `INDEX.md`; target spec with `## Requirements` |
| `/run-design` | yes | `_template.md`, `INDEX.md`; target spec with `## Requirements` and a recorded `## Split` decision (`Not split`, or `Split from`); topics `data-layer`, `shared-types` when the spec touches them |
| `/run-decompose` | yes | Stack config; spec with `## Requirements` IDs and `## Code shape`; topic `data-model` when the spec adds or changes persisted storage or fixtures; topics for packages in spec Metadata |
| `/run-task` | yes | Stack config (`unit_test`, `typecheck`, `layers`); spec + tasks file; topics for packages in the task meta |
| `/feature-check` | yes | Stack config `unit_test`; `scenario_test` and `e2e_dir` when a task maps to `ui`; spec + tasks file; topic `testing`. Writes `## Scenarios` for the task it graded |
| `/run-e2e` | yes | Stack config incl. `e2e_test`, `e2e_dir`; spec + tasks file; topic `testing`. Writes `## Verification` and `## Registry updates` on the tasks file; suite keys unchanged |

A missing `modes` key, or a package with no `modes` entry, is not a stop when the package matches a role pattern: infer `ui` for a `ui-*` or `*-frontend` package and `tdd` for `shared-types`, `api-client`, and `mock-data`. Name that inference in the run summary. A package that matches none of those patterns → stop and ask. Do not invent a mode. A missing `data-model` file is not a stop when the spec adds no storage and no fixture. Note "no registry rule for data-model" and continue. Do not invent a test command or a product convention to fill either gap.

When the check passes, continue the run. The closing reply is the **Run summary** below. Failure uses the report above.

## Run summary

When a `/run-*` step or `/feature-check` finishes or stops, the reply has three parts:

1. **Wrote** — what landed on disk (sections, files, task id, commit). On a stop, what was left in place.
2. **Assumed** — each choice this run made without an answer in the spec or on a prior screen. Unresolved evidence and linter warnings go here. If there are none, `Assumed: none.`
3. **Next** — the next command, a paste-ready brief for another chat, or the question when the run stopped for a human. The first sentence is that action.

A preflight failure uses the report above and skips this summary. Warnings and unresolved evidence do not by themselves end the run.
