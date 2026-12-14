# Applying review findings

Read this when the person asks to apply findings from `/review-pack`, or asks to proceed on findings that have an **Open** line. `/review-pack` itself does not edit code. Phase REVIEW does not use this file; the reviewer there still does not fix.

## What gets applied

- A finding that ends in a **Do** line is ready to apply when the person asks to apply fixes.
- A finding with an **Open** line waits. Apply it only when the person asks to proceed.
- Asking to proceed, or naming an override for one or more findings, applies the **To proceed** line of every open finding the person does not name. A number they name uses their override. Leave a finding untouched only when they explicitly set it aside.
- One message may both apply **Do** findings and proceed on open findings. The commits from the proceed part get no second review pass.

## One commit per fix

Each applied fix is its own commit. Make the change, run the test that covers it, and commit before starting the next fix. The fix commits stay contiguous: no unrelated commit between them.

A fix whose test fails is not committed. It counts as a failed fix.

Use an ordinary commit. Use `git commit --fixup` only when the person asks for a fixup. Git writes the fixup subject, so put the finding id in the commit body.

## Proceed commits are not reviewed again

Commits made because the person asked to proceed — a **To proceed** default, or their override for a number they named — are not sent through `/review-pack` again.

## Stop when fixes are failing

If more than a third of the fixes you attempted fail their test, stop and rethink the approach. Leave the commits already made.

A finding you did not apply because it has an **Open** line is outside that count. It is not a failure, and it is not part of the third.

## A second pass is a new commit

A fix found on a later pass is a new commit on top of the first-pass fix commit. Do not amend it into that commit and do not squash it in. It has to be droppable on its own.
