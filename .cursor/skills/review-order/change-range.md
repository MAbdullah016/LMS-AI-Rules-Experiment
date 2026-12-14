# Change range grammar

Matches `scripts/review_order.py`. Run from anywhere inside a git repository.

## Arguments

Positional: zero or more targets. Flags: `--working`, `--base <ref>`, `--drop <path>` (repeatable).

| You want | Pass |
|---|---|
| About to commit (dirty tree) | *(nothing)* or `--working` |
| One commit only | `<sha>^!` |
| That commit through HEAD (committed) | `<sha>` |
| Same + local edits | `<sha> --working` |
| Explicit tip-to-tip | `<base>..<head>` |
| MR / branch (merge-base) | `origin/main...<branch>` or `<branch>` |
| Base not default | `--base <ref>` with `<branch>` or defaults |
| Clean tree, whole branch | *(nothing)* — merge-base(default_base, HEAD)..HEAD |
| Several commits | multiple SHAs (contiguous → one range; else union) |

**Default base:** `origin/HEAD`’s branch, else `main` / `master` / `origin/main` / `origin/master`. Override with `--base`.

**`--working`:** range must end at `HEAD`; for a branch target, that branch must be checked out.

## Untracked

Included when diffing the working tree (`head` unset). List with `git ls-files --others --exclude-standard`. `--drop` must match untracked paths or the script errors.

## Probes

The script uses `git diff --find-renames` and whitespace-ignored line counts (`-w`) for table **Δ**.
