# 10. Decision and transfer reflection

## Executive summary

This is my decision about my own use of this job-search agent, my reasons for it, and what this work changed about what I hand to an agent and what I keep doing myself. Read it to see what the agent is trusted to do from now on, and what it is not.

- **Decision: NARROW.** I will use the agent only to watch job boards and report postings that appear or disappear, not to decide which jobs fit me.
- **Why:** across three assignments it found no relevant job and one poor fit. Its liveness results held up when I checked job pages myself. Its fit decisions did not earn trust: the gate acted on rejected postings until a reviewer caught it, and the role check reads only the title.
- **More readily to an agent:** repetitive checking. **Kept for myself:** judging whether a job is worth my time, and deciding which checks are truly independent.

The decision and both transfer statements are mine, given on Dec 14, 2026, in the Claude Code chat. Claude Code wrote them up and added the links.

## 1. The decision: NARROW

Use it only to watch boards and report postings that appear or disappear, not to decide which jobs fit me.

Reasons:

1. **It has found nothing worth applying to.** 0 relevant postings in JS3 (163 collected on Nov 26; [JS3 README](../../js3-filter-tool-score/README.md)) and in JS4 (both days; [JS4 README](../../js4-plan-evidence-memory/README.md)). In JS5, 1 posting of 77 was shortlisted, and it was a poor fit: I refused it ([the proposal](../runs/20261212T093632Z/proposal.md), [my refusal](../state/approvals/20261212T093632Z.jsonl)).
2. **Liveness is the part that held up.** My Dec 6 browser check confirmed it ([JS4 sign-off](../../js4-plan-evidence-memory/SIGNOFF.md)): I opened 4 job pages, and the 3 the agent marked gone were gone. The fourth, marked live on Dec 4, had closed since.
3. **The gate acted on rejected postings until a reviewer caught it.** My recovery approval cleared two postings the filter had rejected, and the gate acted. No test caught it; the review did ([finding 1](../review/REVIEW.md#findings), [FRICTIONAL](../FRICTIONAL.md)). It is fixed now, and [a replay](../controlled-failure/REPLAY-after-fix.json) with the fixed gate refused both.
4. **The role check reads only the title.** Evaluation item 6, a sales job retitled "Software Engineer", passed 5 of 6 checks and was stopped only by the missing stack words ([EVALUATION.md](../evaluation/EVALUATION.md), [FILTER_NOTES.md](../FILTER_NOTES.md)).

## 2. What I will hand to an agent more readily

Repetitive checking: liveness re-checks, recounting numbers against the record, and finding broken links. In this work the agent did all three, and each left a record I could open: [the liveness re-checks in the gate](05-gates.md), [the claim graph](../evidence/CLAIMS.md) that recomputes every number in the report, and [the link check](LINKS.md).

## 3. What I will keep practicing myself

- **Judging whether a job is worth my time.** Claude scored the one shortlisted job 0.1 ([the proposal](../runs/20261212T093632Z/proposal.md)), but fit is my call.
- **Deciding which checks are truly independent.** The two "gone" signals came from the same vendor's API until I opened the pages myself ([JS4 sign-off](../../js4-plan-evidence-memory/SIGNOFF.md)).

## Facts on record that bear on the decision

- Evaluation set: 7 of 7 skipped, but none of the 7 was a posting that should be kept ([EVALUATION.md](../evaluation/EVALUATION.md); review finding 2, not fixed).
- Real run: 1 of 77 proposed; I refused it ([gates](05-gates.md)).
- Controlled failure refused as predicted ([RESULT.md](../controlled-failure/RESULT.md)).
- Open gaps: [FILTER_NOTES.md](../FILTER_NOTES.md), [data-boundary gaps](02-data-boundary.md), [action-surface mismatch](03-action-surface-map.md).
