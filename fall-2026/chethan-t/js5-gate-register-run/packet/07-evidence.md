# 7. Evidence

## Executive summary

This is the index of everything that shows what the agent did, with each claim tied to the file that proves it. Read it when you want to check a number rather than take it on trust.

Of 30 claims (26 in the Dec 12 report, 4 added for the Dec 14 fixes), 26 are supported by a record that gives the same value, and 4 hold only in a narrower form. None is left without a record: the two that had none (the 5 gate mutations and the conformance check) were re-run on Dec 14 and their outputs saved; the conformance claim holds only in a narrower form, because the folder has grown since Dec 12. One supported claim records a mistake: on Dec 12 the gate acted on a recovery shortlist whose two postings had both failed the filter. That was fixed on Dec 14, and a replay with the fixed gate refused both. One claim with no record behind it was removed. The core results: the evaluation set skipped 7 of 7 postings, the real run proposed 1 of 77, and the controlled failure was refused as predicted.

## The claim graph

[evidence/CLAIMS.md](../evidence/CLAIMS.md) is the graph, recomputed by `evidence/check_claims.py` from the files below. The key narrower claim: "every shortlisted job is live" holds only as of 09:36Z on Dec 12 for the real proposal (claim R8).

## Records

| What | File |
|---|---|
| Evaluation set: 7 items, skip rate, what fooled it | [evaluation/EVALUATION.md](../evaluation/EVALUATION.md) |
| Real run report (JS4's report format) | [runs/20261212T093632Z/report.md](../runs/20261212T093632Z/report.md) |
| Real proposal | [runs/20261212T093632Z/proposal.md](../runs/20261212T093632Z/proposal.md) |
| Controlled failure | [controlled-failure/RESULT.md](../controlled-failure/RESULT.md) |
| Changed-posting demo (SYNTHETIC, SIMULATED) | [demos/changed-posting/RESULT.md](../demos/changed-posting/RESULT.md) |
| Test run record (130 passed, before the fix) | [evidence/tests-20261214T010612Z.txt](../evidence/tests-20261214T010612Z.txt) |
| Test run record (132 passed, after the fix) | [evidence/tests-20261214T014847Z.txt](../evidence/tests-20261214T014847Z.txt) |
| The 5 gate mutations, re-run Dec 14 with a stored script: 5 of 5 caught | [evidence/mutations-20261214T031151Z.txt](../evidence/mutations-20261214T031151Z.txt) |
| Conformance check on the whole folder, Dec 14: 92 files, all conform | [evidence/conformance-20261214T031223Z.txt](../evidence/conformance-20261214T031223Z.txt) |
| Replay of the recovery decision with the fixed gate (labeled REPLAY) | [controlled-failure/REPLAY-after-fix.json](../controlled-failure/REPLAY-after-fix.json) |
| Run log entries | [logs/runs/fall-2026-chethangowda-git-1.md](../../../../logs/runs/fall-2026-chethangowda-git-1.md) (moved from `logs/RUN_LOG.md` on Dec 14; see FRICTIONAL 15) |

## Reused from JS4

The location and work-authorization checks that decide the gate's must-know claims come from JS4's claim/check matrix: [JS4 MATRIX.md](../../js4-plan-evidence-memory/evidence/MATRIX.md).
