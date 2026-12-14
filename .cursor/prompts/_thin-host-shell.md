# Thin host-backed app shells

**Opt-in.** Applies only when Stack config (`docs/context-registry/workflow.md`) sets `thin_host_shell: yes`. When it is absent or `no`, BUILD, REVIEW, and the orchestrator ignore this file. Single source — the other prompts point here and do not restate it.

Product registry **Rules** override for paths and naming.

Applies to thin app shells that call a **native or host runtime** (WASM, JS bridge, WebView plugin, etc.) over **loose wire objects** — plain JSON-like payloads. The contract is enforced by **native tests**, not duplicated TypeScript DTO trees.

## Layering

| Layer | Responsibility |
|-------|----------------|
| **Native / host** | Business logic; grouped API on a global or injected host; map domain → wire once. |
| **Host bridge module (app)** | Resolve the host global; one `bind*` function per feature in **one module** (casts only inside bind); return callables for the shell. **Do not** export wire interfaces that mirror native shapes. |
| **Boot / router** | `route` → `bindFeature()` → `createPage(deps)`. No wire parsing or host casts in boot. |
| **Page modules (app shell)** | Per-screen state, wire access, outcome allow-lists, copy, DOM paint; injectable deps in tests. |
| **Shared UI package** | Multi-screen primitives only (chrome, confirm model, overlay treatment). Not one-off screen copy for a single route. |

## BUILD (thin shell / host bridge)

- Screen-specific labels, empty states, and error copy live in the **app shell page module**, not in a shared `ui-*` package.
- Extend `derive*` / view-model helpers in shared UI **only** when reused across multiple routes or products; do **not** add `derive*PageModel` for a single shell screen.
- **Host access:** per-feature binding in one host bridge module; no scattered casts in boot; no parallel `adapters/` trees unless the task documents an exception.
- Do **not** recreate native wire contracts in TS (`*Wire`, `*Port`, `*FromJs` mappers) when the product registry says wire + native tests are authoritative.
- **Domain interpreters:** rich UI (e.g. React `ui-*`) uses shared `derive*` / `*-gates` per registry frontend rules. **Exception:** thin host-backed shells use **page modules** for presentation rules instead of new shared `derive*`.

## REVIEW smells (→ REVISE)

- Per-screen `derive*PageModel` (or equivalent) in shared UI for a **single** host-bridge route when registry puts presentation in the shell.
- Boot-time cast / wire parsing instead of `bind*` in the host bridge module.
- Exported TS types mirroring native wire shapes from the app layer.
- New adapter file per feature when the standard is **one** host bridge module.

## Orchestrator / decomposition

- **Task brief — Domain interpreters:** for host-backed shell tasks, default to **page module** presentation; do not instruct BUILD to “extend `derive*`” unless the change is shared across multiple routes/products.
- **Native-bridge-only tasks** must not require shell/UI edits unless the task explicitly scopes shell work.
- **Shell rewire tasks** follow the product registry shell template — not this file’s path/naming detail.
