# Correctness review (shared)

Couplings, failure paths, tests, and comments — the same bar for phase REVIEW (after gates) and `/review-pack` lens A.

The reviewer exists because the building agent shares the blind spot that produced the code. Lint and tests pass when no code path exercises the failure yet.

## 1. Couplings and fallbacks

- A key, id, or string that two files must agree on and nothing enforces: a magic-string key, a label key against the template that reads it, a query-field list against the caller that builds the query.
- A fallback that is silently empty or wrong when the lookup misses, or that differs from the stored text (casing, punctuation).
- A formatting or localization assumption no rendered UI has exercised.
- Markup or logic copied from a sibling in the same feature (grep the feature's other modules in the same layer).

## 2. Failure paths

For anything **async, stateful, or lifecycle-related** — a network call, a store effect, a subscription, a timer, a created server-side resource, an overlay, paging — list the failure paths and check each against the code, not the happy path alone:

| path | the question |
|---|---|
| request fails | does state return to idle, and can the same trigger fire again without a bound? A state change that re-emits into a "load more" or retry is a loop. |
| empty or short result | does "nothing came back" end the work, or leave it asking again? |
| overlapping calls | what happens when a second request starts while the first is in flight (drop, cancel, or reset while a late response still lands)? |
| closed or destroyed mid-flight | is a server-side resource deleted on every close path, including before its id is known, and on unload? Does the server tolerate delete at that moment? |
| inputs arrive one at a time | does the UI depend on the order its inputs are set? |
| never-arriving event | when a push or status event does not come, can the user leave? |
| stale leftovers | does a clear or reset leave the previous subject's data visible? |

Each path needs a test that would fail if handled wrongly, or an explicit **not applicable — why** in the task or PR notes. A path only a running server or browser can show is an **e2e** or manual-step candidate, named as such — not skipped silently.

## 3. Tests

- Would each test fail if the logic were wrong? A test that sets inputs in one fixed order, or only feeds success responses, passes either way.
- A changed source file with no changed test is named, with the reason.

## 4. Comments

Flag comments that narrate the build instead of the system, restate the line, or tie two files together in prose that will go stale.

## How to brief the reviewer

Facts, not conclusions: the task or intent text, the diff, the rules the change touches, and raw evidence as data — not your verdict dressed up as fact. End with `NO FINDINGS` or an explicit list.

## Scope note

[repo-consistency.md](repo-consistency.md) covers whether the change introduces a **second way** the repo already standardizes. Phase REVIEW applies it on the **task diff**, and `/review-pack` lens B applies it on the **full map range**.
