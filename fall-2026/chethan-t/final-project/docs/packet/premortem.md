# Premortem — API Impact

> Written 2026-12-19, before any code exists. Drafted with Claude from my answers in a claude.ai chat;
> see SOURCES.md. This prediction must be committed before implementation starts.

## The failure I predict

**The fix agent cites a line that doesn't exist, or a line whose content isn't what it claims,
and the tool edits code on the strength of that citation.**

## Why I expect it

- Language models are known to produce confident but wrong line numbers and quoted code.
- **Line drift:** after one location in a file is fixed, later lines in that file can move. If the
  loop still uses the scanner's original line numbers, the next citation points at the wrong
  line even though the model did nothing wrong.
- The SYNTHETIC frontend has several affected lines in the same file: case 08 changes two
  adjacent lines in `src/lib/mappers.ts` (35 and 36) and two in `src/api/types.ts`, so drift
  within one file is likely, not hypothetical.

## How it would show up

- An edit lands on a line the scanner never confirmed, or on the wrong statement.
- The quoted "before" code in the agent's response doesn't match the file.
- The final diff touches lines outside the confirmed set.

## The independent check that must catch it

Before any edit, code (not the model) checks every citation in the agent's response:

1. The cited file exists inside the scratch copy.
2. The cited line exists in the file **as it is now**, after earlier edits.
3. The text the agent quotes for that line matches the file exactly.
4. The location is in the scanner's confirmed set, with line numbers updated after each
   earlier edit (or the scanner rerun on the current file).

If any check fails, the edit is blocked, the failure is logged in `runs/`, and the attempt counts
against the budget. The agent may retry with the current file content; if the budget runs out,
the location is marked refused and shown to the owner at the gate.

## How I will trigger it on purpose

- **Seeded case (labeled SEEDED):** a replay-mode response citing a line past the end of `src/lib/mappers.ts`.
- **Seeded case (labeled SEEDED):** a response citing a real line with quoted text that doesn't match.
- **Drift case (real run):** dev case 08, where the second citation in each file depends on line
  numbers being updated after the first fix.

## Reviewed recovery

The owner reads the blocked-edit log, confirms no file changed and no pull request was opened,
then reruns or accepts the refusal. The recovery is recorded in `evidence.md` with the exact
commands and output.

## What this check will not catch

- A correct citation with a fix that's wrong in meaning. `tsc`, the tests and the owner's review
  of the diff are the only defenses there.
- A scanner miss: if the scanner never confirms a location, the citation check has nothing to
  compare against, and the evaluation's found-breaks score is the only signal.
