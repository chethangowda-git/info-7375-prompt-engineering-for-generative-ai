# Planted error: 99 in the claim, 42 in the trace

## Executive summary

This shows that the agent's summary numbers are checked against its own record of what it did, and that a wrong number is caught. A summary was deliberately falsified: it says 99 postings, while the record it summarizes has 42. The check caught it and dropped the claim. The real Day 1 summary passed the same check on every number.

## Run record

- Command: `python3 -m agent.demos planted 20261127T075858Z` (no network)
- **PLANTED** inputs: `trace.PLANTED.jsonl` holds the first 42 rows of the real Day 1 `runs/20261127T075858Z/trace.jsonl`. `summary.PLANTED.json` is a recount of those 42 rows with `postings` changed to 99 by hand, and is labelled `_label` inside the file.
- Output: `result.json`

## Result

| Input | Field | Summary claimed | Recount of the trace file | Result |
|---|---|---:|---:|---|
| PLANTED | postings | **99** | **42** | **fail → claim dropped** |
| PLANTED | relevant, rejected, cannot_tell, new, by_board | (recount) | (recount) | pass |
| Real Day 1 | all 6 fields | 163 / 0 / 163 / 0 / 163 / {hubspotjobs 141, analyticpartners 22} | same | pass, none dropped |

The checker (`agent/checks.py` `check_summary` and `recount`) reads both files back from disk, as it does in a real run. The same test case runs in `tests/test_claims_checks.py::test_planted_99_in_claim_42_in_trace_is_caught`.

## Limits

The recount catches a summary that does not match the trace. It does not catch an error inside the trace itself.
