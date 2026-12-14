# Proposal (SYNTHETIC): SYNTHETIC-recovery-20261212T093632Z

## Executive summary

**This proposal is SYNTHETIC: it was made by hand for a test, not by the agent from a run.**

This is the shortlist the job-search agent proposes from its run on 2026-12-12, waiting for Chethan's yes or no. Nothing happens until he approves it, and his approval covers exactly these postings: if any one of them changes, the approval stops counting.

- **2 postings** are proposed (one review covers at most 10).

- 0 postings are deferred (not yet) and 0 need the school's international student office (DSO); 0 were skipped by the filter.

## Record

| | |
|---|---|
| Label | SYNTHETIC |
| Proposal id | SYNTHETIC-recovery-20261212T093632Z |
| Run | 20261212T093632Z |
| Built (UTC) | 2026-12-12T09:37:58Z |
| Scope | boards analyticpartners, atlassp, hubspotjobs; run date 2026-12-12 |
| Fingerprint (SHA-256) | `07c29fa9b1b04a795f99dda4f09999a4d8d5602919c0950ba0f9f8ea28976a70` |
| Expires | 24 hours after approval, or at the next run, whichever comes first |

## Shortlist

| Board | Id | Title | Verdict | Score | URL |
|---|---|---|---|---:|---|
| analyticpartners | 006928a3-9a6d-49a3-be4f-46d77f0bb302 | Data Science Co-Op / January 2027 | rejected | — | https://jobs.lever.co/analyticpartners/006928a3-9a6d-49a3-be4f-46d77f0bb302 |
| analyticpartners | 04ae2786-11bc-42bd-975c-b9d406e13d82 | Senior Manager of Sales Development | rejected | — | https://jobs.lever.co/analyticpartners/04ae2786-11bc-42bd-975c-b9d406e13d82 |

## Not yet (deferred)

- none

## Someone else (DSO)

- none

## What Chethan types

```bash
# approve (only Chethan; type your name and the fingerprint you reviewed)
python3 -m gate.approve state/proposals/SYNTHETIC-recovery-20261212T093632Z.json --approver "Chethan" --fingerprint 07c29fa9b1b04a795f99dda4f09999a4d8d5602919c0950ba0f9f8ea28976a70
# or refuse
python3 -m gate.approve state/proposals/SYNTHETIC-recovery-20261212T093632Z.json --approver "Chethan" --fingerprint 07c29fa9b1b04a795f99dda4f09999a4d8d5602919c0950ba0f9f8ea28976a70 --refuse --reason "<why>"
# then let the gate re-check every posting through the board API and decide
python3 -m gate.check state/proposals/SYNTHETIC-recovery-20261212T093632Z.json
```
