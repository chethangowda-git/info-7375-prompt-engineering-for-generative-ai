# 5. Gates

## Executive summary

This lists every point where the agent had to stop for a person, who cleared it, and the record that shows it. Read it to tell a human decision from a simulated one.

Two real human decisions were made in Job-Search Agent 5, both by Chethan on Dec 12: he refused the real shortlist and approved the recovery shortlist. Two other approvals were simulated by demo code to test the gate, and they are labeled so. The gate refuses a simulated approval on a proposal labeled REAL, but the label is not part of the fingerprint: if a real proposal's label were edited to SYNTHETIC, a simulated approval would count (review finding 6, reproduced in memory; not fixed). The final sign-off has not been given yet.

## The approval gate

The rules: [APPROVAL.md](../APPROVAL.md). The code: [gate/core.py](../gate/core.py) (`approval_problems`, `decide`).

| Proposal | Label | Cleared by | Decision | Gate result | Record |
|---|---|---|---|---|---|
| `20261212T093632Z` | REAL | **Chethan**, 10:31:57Z Dec 12 | refuse ("Stack mismatch (Power BI, C#, .NET), team-lead role, Master's required; not a fit for Arjun") | refuse, 0 network | [approval](../state/approvals/20261212T093632Z.jsonl), [decision](../state/decisions/20261212T093632Z.jsonl) |
| `SYNTHETIC-recovery-20261212T093632Z` | SYNTHETIC | **Chethan**, 10:32:09Z Dec 12 | approve | act: both postings re-checked live | [approval](../state/approvals/SYNTHETIC-recovery-20261212T093632Z.jsonl), [decision](../state/decisions/SYNTHETIC-recovery-20261212T093632Z.jsonl) |
| `SYNTHETIC-controlled-failure-20261212T093632Z` | SYNTHETIC | SIMULATED by the demo script (not a person) | approve | refuse: 5831802 gone (404) | [approval](../state/approvals/SYNTHETIC-controlled-failure-20261212T093632Z.jsonl), [result](../controlled-failure/RESULT.md) |
| `SYNTHETIC-changed-posting` | SYNTHETIC | SIMULATED by the demo script | approve | act, then refuse after one title changed | [result](../demos/changed-posting/RESULT.md) |

Chethan typed both of his decisions; Claude Code executed the commands ([FRICTIONAL.md](../FRICTIONAL.md), entry 1).

## Not yet and someone else

- **Not yet (defer):** no posting in the real run was deferred; the rule is tested (`tests/test_gate_core.py`).
- **Someone else (DSO):** no posting in the real run matched an escalation phrase; the rule is tested, including the register's "without sponsorship, now or in the future" case ([REGISTER.md](../REGISTER.md), "Deferral case").
- **Pause:** never used outside the tests.

## Earlier gates

- JS2's permission gate: [JS2 GATE.md](../../js2-loop-tools-diff/GATE.md).
- JS3 and JS4 sign-offs, signed by Chethan: [JS3 SIGNOFF.md](../../js3-filter-tool-score/SIGNOFF.md), [JS4 SIGNOFF.md](../../js4-plan-evidence-memory/SIGNOFF.md).
- **JS5 sign-off: not given.** It needs Chethan.
