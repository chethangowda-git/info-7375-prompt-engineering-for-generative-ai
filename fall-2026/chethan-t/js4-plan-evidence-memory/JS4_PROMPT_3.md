# JS4 prompt, round 3

## Executive summary

This is the third and last instruction I gave Claude Code for this assignment, copied exactly. In it I asked to finish JS4: save the prompts, add a v1.2 change-log entry to the plan, do the Day 2 run, draft the README, sources, frictional log and sign-off, then run the tests and stop before pushing.

## Provenance

- Sent: Dec 4, 2026, in a new Claude Code session (the Nov 27 session had ended).
- Copied from the message as I pasted it. Not reconstructed.

## The prompt (verbatim)

```text
Finish JS4. Commit each part separately. Don't touch the JS3 SIGNOFF.md edit or the
.numbers file.

1. Save my previous round-2 prompt and this one as JS4_PROMPT_2.md and JS4_PROMPT_3.md
   (reconstruct round 2 from the session if needed, and say it was reconstructed).

2. PLAN.md change log: add a "v1.2 (Dec 4)" entry. Do not edit sections 1-9.
   - The CAD pay-currency rule, with why it was added.
   - Cite the six built-but-uncited items: #3 lock, #14, #15, #18, #21, #26.
   - Day 2 moved from Nov 28 to Dec 4 because the work paused for a week, so the diff
     covers 7 days, not 1.
   Update the header line to "Version: v1.2 (see change log)".

3. Run Day 2 for real now, within the budgets. Show the Nov 27 -> Dec 4 diff and one
   posting that memory listed as live that is now gone (re-checked by its own
   liveness check). If the diff is empty, keep that as the honest result and add a
   separate comparison against the Nov 26 data, labeled SEEDED.

4. Drafts:
   - README.md: language, toolchain versions, exact commands, what ran.
   - SOURCES.md.
   - FRICTIONAL.md: only real events from the sessions, each with a commit, test,
     or prompt.
   - SIGNOFF.md in the exact format from ASSIGNMENT.md. "How" must say honestly that
     Claude wrote the tests and code, and that I made the plan decisions, review
     verdicts, and counterexample choice. "Not checked" needs at least 3 real items.
     Leave "Signed or withheld:" blank.
   - Driver's seat table, including why deciding which check counts as independent
     stays mine.

5. Run all tests, then STOP. Don't push. Show me what changed and what's left for me.
```
