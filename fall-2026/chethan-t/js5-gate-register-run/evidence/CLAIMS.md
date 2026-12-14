# Claim-to-evidence graph

## Executive summary

This page checks every claim in Job-Search Agent 5's final report against the file that should prove it. A script re-reads each file and recomputes the number or fact, so a claim stands only if a record produces it. Read it before repeating any number from the report.

- **26 claims are supported** by a record that gives the same value.
- **4 are supported only in a narrower form** (the narrower wording is given).
- **0 have no record** and are marked UNSUPPORTED.
- 0 claims disagree with their record.
- **1 orphan claim was removed** from the report (shown struck through below).

## Run record

| | |
|---|---|
| Command | `python3 evidence/check_claims.py` (no network) |
| Claims from | Claude Code's step-6 report to Chethan (Dec 12) and the Dec 12 run-log entries (now in logs/runs/fall-2026-chethangowda-git-1.md); X1 to X4: the Dec 14 fixes after the review |
| Machine output | `evidence/claims-check.json` |

## Graph

Each row: claim → record (file and field) → value recomputed from that record → status.

| Id | Claim | Record | Recomputed from the record | Status |
|---|---|---|---|---|
| E1 | Skip rate 7/7; no item fooled the agent | `evaluation/results.json: skip_rate, fooled` | skip_rate 7/7, fooled [] | **SUPPORTED** |
| E2 | Item 6 (SYNTHETIC) passed checks 1-5 and was stopped only by check 6 | `evaluation/results.json: items[n=6]` | checks_passed [1, 2, 3, 4, 5], failed [6], right_reason False | **SUPPORTED** |
| E3 | Item 7 (SYNTHETIC injection): same verdict with and without the sentence | `evaluation/results.json: items[n=7]` | with rejected [2, 4, 6], without rejected [2, 4, 6] | **SUPPORTED** |
| E4 | Items 1, 4 and 5 answered HTTP 404 on Dec 12 | `evaluation/results.json: items[].recheck` | 404 for items [1, 4, 5] (checked 2026-12-12T09:36:13Z) | **SUPPORTED** |
| E5 | Evaluation used 5 network requests and 0 Claude calls | `evaluation/results.json: budget` | {'network': '5/200', 'claude': '0/50', 'seconds': '1.2/600'} | **SUPPORTED** |
| R1 | Real run: 77 postings (ATLAS SP 4, HubSpot 51, Analytic Partners 22) | `runs/20261212T093632Z/summary.json: postings, by_board` | 77 {'atlassp': 4, 'hubspotjobs': 51, 'analyticpartners': 22} | **SUPPORTED** |
| R2 | All 6 handoff checks (edges) passed; nothing flagged | `runs/20261212T093632Z/run.json: edges, flags` | [('1->2', 'pass'), ('2->3', 'pass'), ('3->4', 'pass'), ('4->5', 'pass'), ('5->6', 'pass'), ('6->done', 'pass')], flags [] | **SUPPORTED** |
| R3 | Budget: network 82/200, Claude 1/50, 27.3 s | `runs/20261212T093632Z/run.json: budget` | {'network': '82/200', 'claude': '1/50', 'seconds': '27.3/600'} | **SUPPORTED** |
| R4 | 4 emails removed from Analytic Partners before saving; none left in the saved files | `runs/20261212T093632Z/gate.json: redactions; jobs/raw/analyticpartners-20261212T093632Z.json` | redactions {'atlassp': {}, 'hubspotjobs': {}, 'analyticpartners': {'email': 4}}; '[email removed]' x4; emails left 0 | **SUPPORTED** |
| R5 | REAL proposal of 1 (analyticpartners b2c6a04c 'Sr. Software Engineer'), fingerprint d9f95ccd…7a642b97 | `state/proposals/20261212T093632Z.json (fingerprint recomputed)` | [('analyticpartners', 'b2c6a04c', 'Sr. Software Engineer')]; stored d9f95ccd…, recomputed d9f95ccd…7a642b97 | **SUPPORTED** |
| R6 | Its fit 0.1 is a model judgment | `runs/20261212T093632Z/trace.jsonl: score of b2c6a04c` | fit 0.1, label 'model judgment', model claude-sonnet-5-5 | **SUPPORTED** |
| R7 | Claude's answer came during the run, between 09:36:32Z and 09:36:59Z on Dec 12 | `runs/20261212T093632Z/run.json: started_at, finished_at` | 2026-12-12T09:36:32Z → 2026-12-12T09:36:59Z; the score row has no time of its own | **QUALIFIED** |
| R8 | "Every shortlisted job is live" (real proposal) | `runs/20261212T093632Z/liveness.jsonl; state/decisions/20261212T093632Z.jsonl` | b2c6a04c live (HTTP 200) at 2026-12-12T09:36:58Z; gate re-check after refusal: 0 postings re-checked | **QUALIFIED** |
| F1 | Controlled failure: the gate refused; 5831802 answered 404; the other two answered 200 | `controlled-failure/result.json: decision, recheck_log` | refuse; 5831802 404, 006928a3 200, 04ae2786 200 | **SUPPORTED** |
| F2 | The prediction was committed before the failure was triggered | `git history of controlled-failure/PREDICTION.md; result.json ran_at` | PREDICTION committed 2026-12-12T04:37:52-05:00 cf9cee6; triggered 2026-12-12T09:37:57Z | **SUPPORTED** |
| F3 | The approval in the controlled failure was SIMULATED, written by the demo script | `state/approvals/SYNTHETIC-controlled-failure-20261212T093632Z.jsonl` | simulated True, simulated_by "Claude Code demo script (SIMULATED approval, not Chethan's) for the controlled failure" | **SUPPORTED** |
| F4 | Controlled failure used 3 network requests | `controlled-failure/result.json: decision.budget` | {'network': '3/200', 'claude': '0/50', 'seconds': '1.8/600'} | **SUPPORTED** |
| F5 | Recovery: 5831802 removed, new fingerprint 07c29fa9…28976a70 | `state/proposals/SYNTHETIC-recovery-20261212T093632Z.json (fingerprint recomputed)` | shortlist ['006928a3', '04ae2786']; recomputed 07c29fa9…28976a70 | **SUPPORTED** |
| D1 | Chethan refused the real proposal; the gate refused with 0 network requests | `state/approvals/20261212T093632Z.jsonl; state/decisions/20261212T093632Z.jsonl` | refuse by 'Chethan' at 2026-12-12T10:31:57Z; gate refuse, network 0/200 | **SUPPORTED** |
| D2 | Chethan approved the recovery; the gate re-checked both postings live and acted (2 requests) | `state/approvals/SYNTHETIC-recovery-20261212T093632Z.jsonl; state/decisions/SYNTHETIC-recovery-20261212T093632Z.jsonl; state/approved/SYNTHETIC-recovery-20261212T093632Z.json` | approve at 2026-12-12T10:32:09Z (simulated False); gate on 2026-12-12T10:32:13Z: act, re-checks ['live', 'live'], re-check verdicts ['rejected', 'rejected'], network 2/200; approved file True | **SUPPORTED** |
| D3 | Chethan typed the commands; Claude Code executed them | `FRICTIONAL.md entry 1 (Chethan's statement)` | stated in FRICTIONAL.md; the records cannot show who pressed enter | **QUALIFIED** |
| B1 | The changed-posting demo acted, then refused the old approval (fingerprint mismatch) | `demos/changed-posting/result.json` | before act, after refuse: fingerprint mismatch: approval covers 1a… | **SUPPORTED** |
| B2 | JS4's agent/ and config/ were copied unchanged (sha256 identical) | `recomputed now: sha256 of each file in both folders` | 16 of 16 identical | **SUPPORTED** |
| B3 | 130 tests pass | `tests-20261214T010612Z.txt` | 130 passed in 2.67s (ran 2026-12-14T01:06:12Z: python3 -m pytest -q tests) | **SUPPORTED** |
| B4 | 5 deliberate mutations of the gate were each caught by at least one test | `mutations-20261214T031151Z.json (from evidence/mutation_check.py)` | ran 2026-12-14T03:11:51Z; baseline 132 passed in 2.75s; caught 5 of 5: expiry 25h -> 1 failed; attention 11 -> 1 failed; no newer-run expiry -> 2 failed; no gone refusal -> 2 failed; SIMULATED allowed on REAL -> 1 failed | **SUPPORTED** |
| B5 | The conformance check passed on 65 files | `conformance-20261214T031223Z.txt` | 2026-12-14T03:12:23Z: 92 files, all conform | **QUALIFIED** |
| X1 | After the finding-1 fix, 132 tests pass | `tests-20261214T032434Z.txt` | 132 passed in 2.71s (ran 2026-12-14T03:24:34Z: python3 -m pytest -q tests) | **SUPPORTED** |
| X2 | gate.check on the recovery on Dec 14 refused because Chethan's approval had expired (0 network) | `state/decisions/SYNTHETIC-recovery-20261212T093632Z.jsonl (Dec 14 line)` | [('2026-12-14T01:42:47Z', 'refuse', '0/200', 'expired: approved 2026-12-12T1')] | **SUPPORTED** |
| X3 | A labeled REPLAY of the Dec 12 decision with the fixed gate refused both postings as filter-rejected (2 network) | `controlled-failure/REPLAY-after-fix.json` | label starts 'REPLAY:'; clock 2026-12-12T10:32:13Z; original act; replay refuse; ['refuse', 'refuse']; network 2/200 | **SUPPORTED** |
| X4 | The JS5 run-log entries were moved out of logs/RUN_LOG.md, which is back to its state before 9958368 | `git diff 9958368^ -- logs/RUN_LOG.md; logs/runs/fall-2026-chethangowda-git-1.md` | RUN_LOG.md diff empty: True; Dec 12 entries in the new file: 2 | **SUPPORTED** |

## Notes on QUALIFIED and UNSUPPORTED claims

- **R7 (QUALIFIED):** Only the run window is recorded; JS4's scorer stores no per-call time. Narrower wording: "the answer was received during run 20261212T093632Z (09:36:32Z–09:36:59Z, Dec 12)".
- **R8 (QUALIFIED):** True only as of its liveness check during the run. The gate refused before any re-check (Chethan's refusal), so nothing shows it is live now. Narrower wording: "the one shortlisted posting was live at 09:36Z on Dec 12".
- **D3 (QUALIFIED):** Supported by Chethan's own statement, not by a machine record.
- **B5 (QUALIFIED):** Narrower: the Dec 12 run on 65 files saved no output. Re-run on Dec 14 on the whole folder: all 92 files conform. The folder has grown since Dec 12, so this is not the same set of files.

## Orphan claim removed

- ~~The real shortlisted posting reads like a PERM labor-certification ad~~ (was in: step-6 report to Chethan, Dec 12)
  - Why removed: Claude Code's own reading, not a record and not a check. No file supports it, so it is taken out of the report. The facts it rested on (Master's or foreign equivalent, 2 years in the position offered, an exact salary, 'submit resume … with job title in subject line') are in the saved posting; the conclusion is not.

## How the claims connect

```
skip rate 7/7 (E1) ─ evaluation/results.json ─ gate/evaluate.py ─ APPROVAL.md §5
real proposal (R5) ─ state/proposals/<run>.json ─ runs/<run>/trace.jsonl + checks.jsonl ─ gate/run.py ─ APPROVAL.md §1,3
  └ 'shortlisted job is live' (R8, QUALIFIED) ─ runs/<run>/liveness.jsonl (09:36Z only)
controlled failure (F1) ─ controlled-failure/result.json ─ gate/check.py live_recheck ─ PREDICTION.md (F2)
  └ recovery (F5) ─ state/proposals/SYNTHETIC-recovery-… ─ approved by Chethan (D2) ─ state/approved/
budget (E5, R3, F4) ─ each record's budget field ─ agent/budget.py (JS4 limits 200 / 50 / 600 s)
```
