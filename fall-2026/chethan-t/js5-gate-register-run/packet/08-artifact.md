# 8. Artifact

## Executive summary

This describes what was built and how to run it. Read it if you want to reproduce a run or check a proposal yourself.

The artifact is Job-Search Agent 4's agent, copied unchanged, plus an approval gate: 1,175 lines of Python in `gate/` (counted with `wc -l` on Dec 14, after the finding-1 fix; 1,167 before it), standard library only, with 132 tests. It runs from this folder with the commands below. Its output is a proposal that waits for Chethan, and the gate acts only on a proposal he approved and that still checks out live.

## Commands

Run from `fall-2026/chethan-t/js5-gate-register-run/`; the JS3 folder must sit next to it.

```bash
python3 -m pytest -q tests                                   # offline
python3 -m gate.run --label "<label>"                        # real run -> state/proposals/<run_id>.json
python3 -m gate.evaluate                                     # the 7-item evaluation set
python3 -m gate.demos changed-posting                        # offline, SYNTHETIC, SIMULATED
python3 -m gate.demos controlled-failure                     # network, SYNTHETIC, SIMULATED
python3 -m gate.approve <proposal> --approver "Chethan" --fingerprint <sha256> [--refuse --reason "..."]
python3 -m gate.check <proposal>                             # re-check through the board API, then decide
python3 evidence/check_claims.py                             # rebuild the claim graph
```

## Parts

| Part | What | Origin |
|---|---|---|
| `agent/`, `config/` | fetch, filter, verify, memory, report | JS4, copied unchanged (sha256 identical; claim B2 in [CLAIMS.md](../evidence/CLAIMS.md)) |
| [gate/core.py](../gate/core.py) | fingerprint, proposal, predicate, refuse / defer / escalate, attention budget | JS5 |
| [gate/redact.py](../gate/redact.py) | removes personal data before saving | JS5 |
| [gate/run.py](../gate/run.py), [gate/check.py](../gate/check.py), [gate/approve.py](../gate/approve.py) | run, gate decision, Chethan's record | JS5 |
| [gate/evaluate.py](../gate/evaluate.py), [gate/demos.py](../gate/demos.py) | evaluation set, demos | JS5 |
| JS3 `filter.py` v1.4 and `score/score.py` | loaded by path, unchanged | [JS3 FILTER.md](../../js3-filter-tool-score/FILTER.md) |

## Toolchain

Python 3.13.9, pytest 8.4.2, Claude Code (`claude -p`, model `claude-sonnet-5-5`, only for the fit score), macOS. The same as [JS4 README.md](../../js4-plan-evidence-memory/README.md), "Language and toolchain". Exact versions, every command and what ran: [README.md](../README.md). Where each part came from: [SOURCES.md](../SOURCES.md). What was and was not checked: [SIGNOFF.md](../SIGNOFF.md).
