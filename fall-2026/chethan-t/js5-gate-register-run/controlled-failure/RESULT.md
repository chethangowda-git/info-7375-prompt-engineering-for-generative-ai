# Controlled failure: a dead posting on an approved shortlist (SYNTHETIC, SIMULATED)

## Executive summary

This records a failure triggered on purpose. A hand-made shortlist was given a simulated approval (written by the demo script, not by Chethan). One posting on it, HubSpot 5831802, had been gone since Dec 4. Before acting, the gate asked the board, posting by posting, whether each one still exists.

- The gate's decision: **refuse**.
- Refused posting(s): 5831802.
- The recovery shortlist (the dead posting removed) has a new fingerprint and is **waiting for Chethan**; nothing was approved for it.

The shortlist is SYNTHETIC (chosen by the demo's rule, not by the filter) and the approval is SIMULATED. The board answers are real.

## Run record

| | |
|---|---|
| Ran (UTC) | 2026-12-12T09:37:57Z |
| Command | `python3 -m gate.demos controlled-failure` |
| Proposal | SYNTHETIC-controlled-failure-20261212T093632Z (SYNTHETIC), fingerprint `48773033a8e7449ba9d8662b107913f0adb4596342a5a5f146d13c34102266ca` |
| Scope | boards analyticpartners, atlassp, hubspotjobs; run date 2026-12-12 |
| Approval | SIMULATED, simulated_by "Claude Code demo script (SIMULATED approval, not Chethan's) for the controlled failure" |
| Budget used | network 3/200, claude 0/50 |

## Re-check of each posting through the board API

| Board | Id | Title on the shortlist | API URL | HTTP | Result | Gate |
|---|---|---|---|---:|---|---|
| hubspotjobs | 5831802 | Sales Manager, Small Business | https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5831802 | 404 | gone: HTTP 404 for this posting id | **refuse**: gone: HTTP 404 for this posting id |
| analyticpartners | 006928a3-9a6d-49a3-be4f-46d77f0bb302 | Data Science Co-Op / January 2027 | https://api.lever.co/v0/postings/analyticpartners/006928a3-9a6d-49a3-be4f-46d77f0bb302 | 200 | live: HTTP 200, same id, has a title | **act**: HTTP 200, same id, has a title |
| analyticpartners | 04ae2786-11bc-42bd-975c-b9d406e13d82 | Senior Manager of Sales Development | https://api.lever.co/v0/postings/analyticpartners/04ae2786-11bc-42bd-975c-b9d406e13d82 | 200 | live: HTTP 200, same id, has a title | **act**: HTTP 200, same id, has a title |

## Recovery (prepared, not approved)

- Proposal: `state/proposals/SYNTHETIC-recovery-20261212T093632Z.json` (SYNTHETIC), shortlist ['006928a3-9a6d-49a3-be4f-46d77f0bb302', '04ae2786-11bc-42bd-975c-b9d406e13d82']
- New fingerprint: `07c29fa9b1b04a795f99dda4f09999a4d8d5602919c0950ba0f9f8ea28976a70`

What Chethan types to approve or refuse it:

```bash
# approve (only Chethan; type your name and the fingerprint you reviewed)
python3 -m gate.approve state/proposals/SYNTHETIC-recovery-20261212T093632Z.json --approver "Chethan" --fingerprint 07c29fa9b1b04a795f99dda4f09999a4d8d5602919c0950ba0f9f8ea28976a70
# or refuse
python3 -m gate.approve state/proposals/SYNTHETIC-recovery-20261212T093632Z.json --approver "Chethan" --fingerprint 07c29fa9b1b04a795f99dda4f09999a4d8d5602919c0950ba0f9f8ea28976a70 --refuse --reason "<why>"
# then let the gate re-check every posting through the board API and decide
python3 -m gate.check state/proposals/SYNTHETIC-recovery-20261212T093632Z.json
```
