# 6. Premortem

## Executive summary

This records the failures that were predicted in writing before the agent ran, whether each one happened, and what turned up that nobody predicted. Read it to judge how much of the agent's behavior was foreseen and how much was luck.

Two failures were predicted and both were triggered on purpose. In Job-Search Agent 4, two memory writers racing each other were caught. In Job-Search Agent 5, a dead posting on an approved list was refused by the gate's live re-check. Three findings were not predicted: a sales job renamed "Software Engineer" got through 5 of 6 filter checks, the experience check skips "Sr." titles, and the real run produced a non-empty shortlist after two empty ones.

## Predicted before running

| Prediction | Written | Triggered | Result | Record |
|---|---|---|---|---|
| JS4: lost update when two watchers save from the same memory version | PLAN.md v1 §9, commit `d90eb17`, before any code | Day 1 run, Nov 27 | stale write rejected, merged once | [JS4 PREMORTEM.md](../../js4-plan-evidence-memory/evidence/premortem/PREMORTEM.md) |
| JS5: a dead posting (HubSpot 5831802) on an approved SYNTHETIC shortlist is refused by the gate's live re-check before acting | [PREDICTION.md](../controlled-failure/PREDICTION.md), commit `cf9cee6` at 09:37:52Z Dec 12 | 09:37:57Z Dec 12 | refused: HTTP 404 | [RESULT.md](../controlled-failure/RESULT.md) |

**How much the JS5 prediction risked:** it was committed 5 seconds before the trigger, by Claude Code at Chethan's instruction, after the refusal code existed and its test (`test_gone_posting_refuses_before_acting`) already passed. It shows the check works on the real board API; it was not a bet against an unknown outcome.

## Not predicted

1. **Evaluation item 6 passed 5 of 6 checks** (SYNTHETIC sales job retitled "Software Engineer"): [EVALUATION.md](../evaluation/EVALUATION.md), [FILTER_NOTES.md](../FILTER_NOTES.md).
2. **Check 3 skips "Sr." titles**: [FILTER_NOTES.md](../FILTER_NOTES.md).
3. **A non-empty real shortlist.** JS4's two real runs proposed nothing; the Dec 12 run proposed one posting, which Chethan refused ([the run's proposal](../runs/20261212T093632Z/proposal.md)).
