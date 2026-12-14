# Proposal: 20261212T093632Z

## Executive summary

This is the shortlist the job-search agent proposes from its run on 2026-12-12, waiting for Chethan's yes or no. Nothing happens until he approves it, and his approval covers exactly these postings: if any one of them changes, the approval stops counting.

- **1 posting** is proposed (one review covers at most 10).

- 0 postings are deferred (not yet) and 0 need the school's international student office (DSO); 76 were skipped by the filter.

## Record

| | |
|---|---|
| Label | REAL |
| Proposal id | 20261212T093632Z |
| Run | 20261212T093632Z |
| Built (UTC) | 2026-12-12T09:36:59Z |
| Scope | boards analyticpartners, atlassp, hubspotjobs; run date 2026-12-12 |
| Fingerprint (SHA-256) | `d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97` |
| Expires | 24 hours after approval, or at the next run, whichever comes first |

## Shortlist

| Board | Id | Title | Verdict | Score | URL |
|---|---|---|---|---:|---|
| analyticpartners | b2c6a04c-e8fe-4caf-ba40-0d4b3db809fb | Sr. Software Engineer | relevant | 0.1 | https://jobs.lever.co/analyticpartners/b2c6a04c-e8fe-4caf-ba40-0d4b3db809fb |

Scores are a model judgment (claude -p fit, JS3 scorer B0); they rank, they do not decide.

## Not yet (deferred)

- none

## Someone else (DSO)

- none

## What Chethan types

```bash
# approve (only Chethan; type your name and the fingerprint you reviewed)
python3 -m gate.approve state/proposals/20261212T093632Z.json --approver "Chethan" --fingerprint d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97
# or refuse
python3 -m gate.approve state/proposals/20261212T093632Z.json --approver "Chethan" --fingerprint d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97 --refuse --reason "<why>"
# then let the gate re-check every posting through the board API and decide
python3 -m gate.check state/proposals/20261212T093632Z.json
```
