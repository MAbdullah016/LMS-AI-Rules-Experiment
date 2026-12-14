# Shared review canon

**Single source** for review criteria used by more than one workflow. When you change cross-cutting review behaviour, **edit only these files** — do not copy bullets into `phase-3-review.md`, `review-pack`, or `review-order`.

| File | Contents | Consumers |
|------|----------|-----------|
| [correctness.md](correctness.md) | Couplings, failure paths, tests, comments, how to brief | Phase REVIEW (LLM audit), `/review-pack` lens A |
| [repo-consistency.md](repo-consistency.md) | Second mechanism / duplication / one-way principles, including inside one class and the same-file procedure scan | Phase REVIEW check 12 and `/review-pack` lens B (whole class or module, then the task diff or the branch range) |
| [map-draft-corrections.md](map-draft-corrections.md) | Fix fixture/evidence rows, stop line, row grouping, hint wording | `/review-order`, `/review-pack` step 1 |
| [apply-findings.md](apply-findings.md) | How to apply findings once the person asks: one commit per fix, proceed defaults and overrides, the failure stop | A follow-up turn after `/review-pack`. The review turn does not apply fixes |

Task-only gates (meta paths, `covers`, registry topics, commit on PASS) stay in `.cursor/prompts/phase-3-review.md`. Map merge/output and parallel lenses stay in `review-pack/SKILL.md`. Applying fixes stays in `apply-findings.md`.
