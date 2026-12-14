# 4. Plan

## Executive summary

This is the plan the agent runs to, and the order in which Job-Search Agent 5 was built. Read it to check that the rules came before the code and the prediction came before the failure.

The run itself follows Job-Search Agent 4's reviewed plan unchanged: fetch, filter, check, remember, report, within 200 network requests, 50 Claude calls and 10 minutes. Job-Search Agent 5 added one step at the end, building a proposal that waits for Chethan. The commit history shows the approval rules and the data register were committed before any gate code, the tests before the gate, and the prediction before the controlled failure.

## The run (unchanged from JS4)

- Six steps: load memory, fetch, filter and score, verify, save memory, report: [JS4 PLAN.md §1](../../js4-plan-evidence-memory/PLAN.md#1-steps).
- Stop conditions and refusals: [JS4 PLAN.md §4](../../js4-plan-evidence-memory/PLAN.md#4-stop-conditions-and-refusals).
- Budgets (only Chethan changes them): [JS4 PLAN.md §5](../../js4-plan-evidence-memory/PLAN.md#5-budgets-per-run).
- JS5's step 7: build the proposal and its fingerprint, never approve ([gate/run.py](../gate/run.py)).

## The JS5 build order (from the commits)

| Order | Commit | What |
|---|---|---|
| 1 | `62010c3` | APPROVAL.md v1, written before the gate |
| 2 | `5d82824` | REGISTER.md v1 |
| 3 | `181f3ec` | Chethan's instructions, verbatim ([JS5_PROMPT.md](../JS5_PROMPT.md)) |
| 4 | `1d94cba` | JS4 agent copied unchanged |
| 5 | `87f95c9` | failing gate tests, before the gate code |
| 6 | `55d092d` | the gate |
| 7 | `9662751` | demos (changed-posting ran) |
| 8 | `a8f89b3` | evaluation set ran |
| 9 | `97b5ddc` | real run, proposal not approved |
| 10 | `cf9cee6` | the prediction, alone |
| 11 | `733e122` | controlled failure triggered |
| 12 | `57f6325` | the assignment text (it arrived after Phase 1) |
| 13 | `3720a2a` | Chethan's refusal and approval |

## Deviation

The assignment text was committed last (row 12): Phase 1 was planned from APPROVAL.md, REGISTER.md and Chethan's instructions without it. Recorded in [FRICTIONAL.md](../FRICTIONAL.md), entry 2.
