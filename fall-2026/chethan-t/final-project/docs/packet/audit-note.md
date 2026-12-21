# Audit note — API Impact

## Predictions (written before critique)

Written 2026-12-20T09:17:41Z, before the independent review was run. These are the owner's (Chethan Gowda GT)
predictions of the weaknesses a critique will find.

- It ties grep on finding breaks (17/17 each on held-out) and only wins on false flags.
- Each split was run live once; variation in the model's answers is untested.
- The scanner is untested on destructuring, dynamic property access and similar patterns.
- The app is small and SYNTHETIC; results may not hold on real codebases.

## Findings judged by the owner

Written 2026-12-20T09:29:07Z, after reading `runs/review/review-2026-12-20T09-21-52Z.md` and before any fix.
Judgments and actions are the owner's. Finding IDs are the reviewer's.

### Genuine, to be fixed in code

| ID | Finding (reviewer's summary) | Action |
|---|---|---|
| H2 | A multi-line `after` is accepted, so edits can land outside scanner-confirmed lines | Fix in code: `after` must be one line (amendment A2) |
| H3 | Refuse-class changes with no scan target leave the run `ready` and approvable | Fix in code: any refuse-class change makes the run partial and is shown at the gate (A2) |
| H5 | A refusal after a location was fixed is dropped (held-out 07) | Fix in code: record it and show it at the gate (A2) |
| M5 | The gate does not need a human (`echo approve \|` works) | Fix in code: approve requires an interactive terminal; tests inject input (A2) |
| M11 | Live eval runs are logged as `model: injected` | Fix in code: logs say "live" for live runs (A2) |

### Genuine, to be fixed in docs

| ID | Finding (reviewer's summary) | Action |
|---|---|---|
| H1 | README "Not run" list is out of date (held-out, sandbox-init, PR did run) | Update README to match the run folders |
| H4 | Held-out case 07 depends on amendment A1, which came from its file name | Report held-out with and without case 07; mark 07 as contaminated |
| H6 | The "beat grep on found breaks" criterion was not met (tie) and not reported | State in the evidence that the criterion was NOT met |
| H7 | SOURCES.md, evidence.md, STRANGER-RUN.md are cited but missing | Write SOURCES.md and evidence.md; mark the stranger run as not done |
| M2 | Citation and "zero edits outside confirmed lines" thresholds are not measured by the eval | Report how they were checked, and what was not measured |
| M4 | The PR run has no console output or PR URL in its run folder | Save the owner's terminal output and the PR URL in the run folder |
| M7 | Replay does not check prompts; README replay claims have no saved folders | Describe replay's limit; tie README claims to saved evidence |
| M9 | The premortem's live drift case (dev 08) never happened in a live run | Say so in the evidence |
| L2 | `blocked` is also used when checks pass but fix locations remain | Document the meaning in the docs |
| L6 | `--run-id` is used but not in CONTRACT §1 | Document it |

### Genuine, reported as known limits

| ID | Finding (reviewer's summary) |
|---|---|
| M3 | The refusal score does not count an expected refusal that was edited instead |
| M6 | The approval binds the diff text only (no runId, status or base commit; approval.json not re-read) |
| M8 | The controlled failure repeats one canned answer; R5.4 check 4 is not exercised there |
| M10 | The per-edit tsc check gives little signal when consumers precede the types file |
| L3 | Remaining locations are computed by count subtraction, not set matching |
| L5 | Per-edit error feedback is filtered to the location's lines, not the whole file |

### Partly genuine (labeling only)

| ID | Finding | Judgment |
|---|---|---|
| M1 | Failure-case count not supported | The failure cases are 09, 11, 13 (dev) and 10, 12, 14 (held-out), but they were not labeled anywhere. Action: label them. |

### False positive

| ID | Finding | Reason |
|---|---|---|
| L1 | README claims 129 tests; reviewer counted 127 | 129 tests did run (`bun test`); the reviewer had no shell |
| L4 | Brief says no failing fix reaches the gate | A blocked run reaches the gate but can never be approved |
| L7 | Exceptions to the build rules | These are disclosures, not weaknesses |

## Failed cases

Drafted 2026-12-20 by Claude Code from the run folders only. Reviewed by the owner 2026-12-20.
"Failure cases" are the cases the owner chose to stress the tool: 09, 11, 13 (dev) and 10, 12,
14 (held-out). This section lists what failed in the runs, in those cases and elsewhere.

| Case / run | What happened (from the run folder) | What failed |
|---|---|---|
| held-out 07-rename-error-message (`runs/eval-held-out-2026-12-20T08-03-59-683Z/07-rename-error-message/`) | `src/api/client.ts:18` was fixed on attempt 1 (`body.message` → `body.detail`); `tsc` then reported 1 error on that location. On attempt 2 the model refused, saying the error came from `ApiErrorBody` still declaring `message` and the fix belonged there. `src/api/types.ts:55` was then fixed and the run ended `ready`. | The attempt-2 refusal was dropped from the outcome and never shown at the gate (H5, fixed in A2 after this run). The case also depends on amendment A1, which came from its file name (H4): its result is contaminated. |
| dev 11-remove-user-role (both dev runs) | `User.role` removed with no marker: both locations refused by rule (R5.1), no model call; `tsc` pass, `bun test` FAIL; status `blocked`. | No approvable change: the refusals were correct (2/0), but the frontend's tests still fail against the new spec. The run ends `blocked`, not `partial`; a person must make the product decision. |
| held-out 12-type-change-totalcents | `Order.totalCents` changed from integer to string/decimal: 3 locations refused by rule, no model call; `tsc` pass, `bun test` FAIL; status `blocked`. | Same as dev 11 (3 correct refusals, nothing approvable). |
| dev 09, dev 13, held-out 10, held-out 14 | 09: 2 locations fixed on attempt 1, `ready`. 13: optional field added, change ignored, 0 locations, `ready`. 10: 2 fixed on attempt 1 (`currency,` → `currencyCode: currency,`), `ready`. 14: 4 fixed on attempt 1, `ready`. | Nothing failed in the runs. |
| found-breaks criterion (both splits) | API Impact and grep both found every planted break: 13/13 (dev), 17/17 (held-out), 15/15 (held-out without 07). | The criterion "beats a grep baseline on found breaks" was **not met** (tie). |
| SEEDED controlled failure (`runs/SEEDED-controlled-*`) | All 8 SEEDED citations blocked by the citation check; no file changed; diff empty; `blocked`. | The seeded citations failed, as designed; the check blocked every one. |

## Gap Account

Written 2026-12-20 from the owner's answer in chat. What the independent reviewer
(`runs/review/review-2026-12-20T09-21-52Z.md`: read-only `claude -p` with Read, Grep and Glob, no
shell) could never have found:

- **Runtime behavior.** It could not run `bun test`, `tsc` or the model, so it saw nothing of
  how the tool behaves when run, or how the model's answers vary. It said so itself ("I had no
  shell"), and that is why it counted 127 tests where 129 ran (L1).
- **Anything outside the repo.** It could not see the sandbox pull request on GitHub, the
  claude.ai chat where the packet, cases and answer keys were written, or the owner at the gate.
- **Its own blind spots.** It is the same model family as the builder (Claude), so it may share
  the builder's blind spots.
- **Whether the app is representative.** It cannot judge whether a SYNTHETIC app stands for real
  codebases.
