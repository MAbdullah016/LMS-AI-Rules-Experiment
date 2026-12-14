---
name: ears-consistency
description: >-
  Full read-only audit of pruned screen specs (docs/screens, EARS Requirements per
  _template.md): mechanical lint plus mandatory semantic inconsistency review (internal
  contradictions, cross-screen behavior, Code shape vs API/Mock data vs EARS). Use when the user
  invokes ears-consistency, asks to lint or validate screen MDs, or check EARS consistency.
disable-model-invocation: true
---

# EARS consistency audit

Applies to **any** pruned screen spec under `docs/screens/**/*.md` (student, teacher, admin; page, panel, dialog). Read-only — **do not rewrite** unless the user asks to fix findings.

**Authority:** `docs/screens/_template.md`. Checklist: [reference.md](reference.md). Not `/run-requirements`, `/run-split`, or `/run-design`, and not task decomposition or code review.

## Required workflow (always — do not skip steps)

Invoking this skill means **one complete audit**, not “linter only.” The user must **not** need a second prompt for semantics.

1. **Mechanical lint** — run the script on every path the user gave (default: attached spec).
2. **Peer specs** — for each target, resolve cited foreign `R-*` screens (step 2 below) and re-run lint with peers enabled.
3. **Semantic pass** — read Requirements (and structural sections) on the target **and** every resolved peer; work [reference.md](reference.md) categories **A → H**; record contradictions and misalignments in **Errors** / **Warnings**, not only linter codes.
4. **Report** — use the output template in §4; include **Semantic inconsistencies** even when the linter is clean.

If the user names multiple specs, run steps 1–3 per target and add a **Cross-target** subsection for contradictions between those files.

## 1. Mechanical lint

Skill root = directory containing this file.

```bash
python3 "<skill-root>/scripts/ears_lint.py" <spec.md> [--follow-links] [--discover-peers]
```

**Default for this skill:** pass `--follow-links --discover-peers` on the primary target unless the user opts out.

- Treat linter **errors** as blocking; fold linter **warnings** into the report and re-check during semantics.
- `--discover-peers` maps cited id prefixes (`R-T04-##`, `R-S-05-##`, …) to the owning spec via `docs/screens/**` Metadata **Ref** (handles `R-T-04-##` vs `R-T04-##` typos when the peer file is loaded).
- Extra paths the user attaches are linted too; merge peer lists so cross-refs resolve.

Replace `<skill-root>` with this skill folder path.

## 2. Peer discovery (agent)

After the first lint run:

1. Collect every `R-*-*` cite in the target file (Requirements, Metadata, Navigation, API — whole file).
2. For each id whose prefix is not the target’s own **Ref**, ensure a spec is in the peer set (script `--discover-peers` does this; if a cite stays `UNRESOLVED_CROSS_REF`, search `docs/screens` for `**Ref** | {screen}` or a defining `**R-…-01**` line).
3. **Read** each peer’s cited requirement bullets before claiming cross-screen alignment (category **F**).

Registry and code stay **off** unless the user asks — `/run-requirements` and `/run-design` own registry backfill.

## 3. Semantic pass (mandatory)

Use linter output as input, not as the finished report.

For each finding:

1. Quote conflicting requirement IDs (and API/Mock data lines when relevant).
2. **Severity:** `error` | `warning` | `info`.
3. **One** recommended resolution (merge EARS, move rule out of Layout, reword cite, or open question).

Pay special attention to [reference.md](reference.md) **§ C** (internal contradictions) and **§ F** (cross-screen gates, props vs GET, POST rejection vs UI enablement).

## 4. Output format (chat only)

Do not write a repo file unless asked.

```markdown
# EARS consistency — {REF} — {basename}

**Peers reviewed:** {list or none}

**Linter:** {errors} errors, {warnings} warnings

## Errors
- **E-…** — … (linter and/or semantic)

## Warnings
- **W-…** — …

## Semantic inconsistencies
- **S-…** — … (required section; use “None found” if clean)

## Open questions
| id | question | recommendation |
|----|----------|------------------|

## Clean checks
- {categories A–H with no issues}
```

## 5. Boundaries

- Unbuilt linked specs: verify `R-*` ids exist and quoted behavior matches; do not treat them as implementation authority over the target.
- Prefer one EARS line over duplicating behavior in Layout or API prose.

## Invoke examples (any screen)

- `ears-consistency on docs/screens/student/S-03-lesson-list.md`
- `ears-consistency` with two paths: a dialog spec and its parent page spec
