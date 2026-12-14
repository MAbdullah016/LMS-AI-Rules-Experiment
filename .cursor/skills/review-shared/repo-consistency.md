# Repo consistency review (shared)

Whether the change does something **a second way** the repo already does one way. Same principles for phase REVIEW (check 12) and `/review-pack` lens B (files on the reading map through the stop line). For a shared procedure, both read the whole class or module, not only the diff hunks.

The goal is that two agents asked for the same thing on two different days produce the same shape of code. These principles target **repo consistency**, not generic style taste.

A repeated procedure follows [LAYERING.md](../../../docs/LAYERING.md) § Feature orchestration **Legal shape**. Calling an existing copy is accepted. Two copies in this change become one function. Cite both copies as `file:line`. A new helper with no copy to replace is a finding. Cite that helper and its one call as `file:line`.

## Principles

1. **Reuse before create.** For each new function, component, service, endpoint, constant, label, or type, search for something that already does the job — by behaviour and synonyms, not only by name (shared UI package, API client layer, persistence layer, shared utils). A hit is a finding unless the new code differs in a way you can state. A task brief that calls the copy a one-off does not allow a second copy of a helper, or of a domain interpreter, that already exists. A multi-step stretch that decides the same outcome as existing code is a hit even when the rest of the function differs. Cite both sites as `file:line`. Who counts as the second caller, and when one caller stays inline, is [LAYERING.md](../../../docs/LAYERING.md) § Second caller. Lookalike lines, and a stretch that differs by more than literals, are not a hit. Those two exceptions do not cover **Inside one class** or a second copy of the same multi-step stretch. The test is the shared-procedure test in § Feature orchestration of that doc, and **Same-file procedure scan** below.
2. **Follow the nearest sibling.** Find one or two files that do the same job in the same folder or layer. Compare structure, naming, data fetch, error handling, and localization. A deviation without a reason is a finding. Parallel feature lanes permit separate exports, types, and storage — not duplicate control-flow bodies; cite the counterpart `file:line`. Where this conflicts with principle 1, reuse wins unless the registry documents an exception.
3. **One mechanism per concern.** The repo designates a mechanism for each recurring concern (registry topics, shared transport, shared parse module, established state pattern). Code that hand-rolls a second mechanism is a finding even if it works.
4. **One source of truth for knowledge.** Restating the same rule, mapping, enum values, URL, or magic string in two places is a finding, and so is a key two files must agree on that nothing enforces.
5. **Smallest footprint.** A new abstraction, option, parameter, or file with one caller and no earlier copy to replace; drive-by refactor outside the intent; new presentation styling where a shared component exists — each is a finding when evidence supports it. Replacing an inline copy with a call is accepted (**Legal shape**). Check the call, and that the earlier caller still behaves the same. Do not re-judge steps that already passed. An **Inside one class** extract is that replace.
6. **State at its lifetime.** State used by one branch of a component that serves several belongs in the narrower component.

## Inside one class

Three shapes on one class are findings even when both methods are new in this diff, the bodies are short, and nothing in another file is the counterpart.

- Two new methods whose bodies match once hardcoded arguments are substituted. Collapse them: one method, called with those arguments.
- A new public method whose body only calls a private method the class already has. Call that method when it is already the operation this change needs. When a caller outside the class must use it, widen that method instead of adding a second name.
- The write this change needs already sits inside a method that also does extra work. Extract that write once. Call it from the existing method and from the new caller, and leave the rest of the larger method in place. Calling the larger method runs the extra work. A second method that repeats the write is the finding.

## Same-file procedure scan

Phase REVIEW check 12 and `/review-pack` lens B both run this.

For every production file this change adds or edits, read the whole class or module. Lines outside the diff count, including a copy an earlier task already committed. Compare every new or edited function with the other functions in that file.

Apply the shared-procedure test in [LAYERING.md](../../../docs/LAYERING.md) § Feature orchestration. A second copy already in the file is a finding. Cite both sites as `file:line`. Green tests do not clear it. One caller, with the other copy not yet in the code, stays inline (§ Second caller in that doc).

This scan is not **Inside one class**. Two methods can differ after the stretch and still share it.

## Evidence rules

**A duplicate finding needs a counterpart.** Cite the existing code as `file:line` — the helper that already exists, or the sibling that does it the other way. No counterpart, no duplicate finding. For **Inside one class**, the counterpart is the other new method, the private method, or the larger method that already contains the write, cited as `file:line` in that class. Both methods may be new in this diff. For a shared procedure already in the file, the counterpart is the other function in the same file, including one this diff did not change. A plan line is not a counterpart ([LAYERING.md](../../../docs/LAYERING.md) § Second caller). When this diff replaces that copy with a call, the extract is not a finding. A helper with one caller cites that helper and its one call site as `file:line`.

If the repo already does the thing two different ways, do not pick one; record it as an open question naming both (phase REVIEW: **Notes** or **Review focus**; review-pack: an **Open** line on that finding, with a **To proceed** default that does not choose either side). A repeated shared procedure is not that open question. It is one helper.

**Out of scope:** style a linter owns, naming taste, and anything that is only "I would have written it differently".

## With phase REVIEW check 12

Check 12 in `phase-3-review.md` names task-loop smells (completed-task duplicates, I/O layering, inside one class, etc.). Run **Same-file procedure scan** first. Then apply **this file** on the task diff for principles 1–6 and **Inside one class**. A shared-procedure finding cites both copies as `file:line`. Remote I/O duplication remains governed by [LAYERING.md](../../../docs/LAYERING.md) as cited in check 12.
