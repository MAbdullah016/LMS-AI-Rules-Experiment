# Reading-map draft corrections (shared)

After `review_order.py` (or a hand-built draft), apply these before publishing a map. Used by `/review-order` and `/review-pack` step 1. **Say when you apply them.**

- **Fixtures and evidence are not logic.** SQL or static assets under test fixture trees (e.g. `**/test/resources/**`, `**/test/fixtures/**`) join the row of the test that loads them. Paths under task or screen **evidence** folders and pure spec prose go under **Skipped**.
- **The stop line is a heuristic.** Recompute it after demoting fixtures and evidence.
- **Rows are grouped by what is read together** — a family of related types or modules is one row, not one row per file.
- **A text match stays a check.** Script hints say "check whether" a caller breaks or a name is a second copy. When you rewrite a Check cell, keep that. A name the script suppressed — a conventional name, or a match in 100 or more files — stays off the map.
