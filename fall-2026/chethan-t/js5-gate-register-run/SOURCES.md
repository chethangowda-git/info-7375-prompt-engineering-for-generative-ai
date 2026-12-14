# SOURCES: Job-Search Agent 5

## Executive summary

This lists everything JS5 was built from or relied on: my earlier agents, the public job-board interfaces, the course assignment, and what Claude contributed. Read it to trace any part of the work back to where it came from, and to see which parts were Claude's and which were mine.

In short:
- **Mine:** the approval rules, the register, every gate decision, the predictions, the review verdicts, the Gap Account and the decision.
- **Claude's:** the gate code and all its tests, the evaluation set, the demos, the evidence scripts, most of the packet and these drafts, all under my instructions. A separate Claude session did the review.

## From this repository

| Source | What it is | How JS5 used it |
|---|---|---|
| `fall-2026/chethan-t/js4-plan-evidence-memory/` `agent/`, `config/`, `tests/` (branch `js4-chethan-t` @ `ffa2379`) | my JS4 agent: fetch, filter, liveness by id, memory, budgets | **Copied unchanged** (sha256 identical; `1d94cba`, `87f95c9`). The gate wraps it; JS4's 57 tests still run. |
| `js4-plan-evidence-memory/PLAN.md` | JS4's plan | Its budgets (200 network, 50 Claude, 600 s) apply to every JS5 run |
| `js4-plan-evidence-memory/evidence/MATRIX.md` | JS4's claim/check matrix | Its location and work-authorization checks decide the gate's must-know claims |
| `js3-filter-tool-score/filter.py` v1.4 and `score/score.py` | my JS3 filter and scorer | **Loaded by path, unchanged** (sha256 `b4b3d9da7674…` and `a25e018ae511…`) |
| `js3-filter-tool-score/FILTER.md` | my JS3 filter rules and the fictional persona (Arjun Mehta) | Not changed; two gaps noted in `FILTER_NOTES.md` |
| `js2-loop-tools-diff/GATE.md`, `PERMISSIONS.md` | my JS2 board list, host allow-list and write policy | The boards and the two allowed hosts. Its write policy names only `state/` and `jobs/`; the gate also writes `runs/`, `evaluation/`, `demos/` and `controlled-failure/` (the write-policy gap, packet 03) |
| JS1 `CONTRACT.md` (course repository, branch `js1-chethan-g`) | my JS1 contract | Linked from the packet's brief |
| `SNICKERDOODLE.md`, `AGENTS.md` | the repository's rules | Followed: executive summaries, no invented numbers, model judgments labeled. The student run-log rule in `logs/RUN_LOG.md` was missed at first (FRICTIONAL 15). |

## Course material

| Source | How used |
|---|---|
| `ASSIGNMENT.md`, copied unchanged from the JS5 assignment text I downloaded (`JS5_ASSIGNMENT.md`, sha256 `a1eb602e…`) | Committed `57f6325`; the requirements and the sign-off format come from it |

## Public interfaces (read only, no login)

| Interface | URL pattern | Used for |
|---|---|---|
| Greenhouse Job Board API | `https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true` | posting lists for HubSpot (`hubspotjobs`) and ATLAS SP (`atlassp`) |
| Greenhouse Job Board API | `https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{id}` | each posting's live re-check |
| Lever Postings API | `https://api.lever.co/v0/postings/analyticpartners?mode=json` | posting list for Analytic Partners |
| Lever Postings API | `https://api.lever.co/v0/postings/{board}/{id}` | each posting's live re-check (the gate's re-check before acting) |
| Anthropic, through `claude -p` | (Claude Code under my login) | the JS3 scorer's fit judgment on postings that pass the filter (1 call in the real run), and the review |

Raw board responses are saved in `jobs/raw/`, redacted before saving.

## Written or decided by me (Chethan)

| What | Where |
|---|---|
| APPROVAL.md v1 (including the 7 evaluation items, §5) and REGISTER.md v1, before the gate was built | `62010c3`, `5d82824`; the REGISTER.md addition about posting text sent to Anthropic was made at my request (`eae0e49`) |
| The Step 0 and Phase 1 instructions, including the controlled failure to trigger and its prediction sentence | `JS5_PROMPT.md` (`181f3ec`); `controlled-failure/PREDICTION.md` (`cf9cee6`) |
| Refusing the real proposal, with my reason; approving the recovery proposal | `state/approvals/` (`3720a2a`); typed by me in the Claude Code chat, run by Claude Code (FRICTIONAL 1) |
| My 4 predictions, before the review; the choice of reviewer | `packet/09-audit-note.md` §1 (`bac9e50`) |
| Every review verdict | `review/REVIEW.md` (`8e14133`) |
| Which findings to fix and which to record as not fixed | the commits from `cdc5102` to `946261a` |
| The Gap Account | `packet/09-audit-note.md` §4 (`20eeadf`) |
| The decision (NARROW) and the transfer reflection | `packet/10-transfer-reflection.md` (`0337996`) |
| The persona, boards and budgets | JS3, JS4 |

## What Claude contributed (named per the course AI policy)

| Contribution | Model / tool | Where |
|---|---|---|
| All gate code (`gate/`) | Claude Code (Claude Opus 5.5) | `55d092d`, `9662751`, `4acef2c` |
| All gate tests, written before the gate code but by the same author | Claude Code | `87f95c9`, `9662751`, `cdc5102` |
| The evaluation set's code, the demos, the controlled-failure run, the replay | Claude Code, from my instructions | `a8f89b3`, `9662751`, `733e122`, `58d0e4a` |
| The claim graph, link check and mutation check scripts | Claude Code | `evidence/check_claims.py`, `evidence/check_links.py`, `evidence/mutation_check.py` |
| Packet documents 01–08, the write-up of 09 and 10 around my text, FILTER_NOTES | Claude Code | `665dcdb`, `20eeadf`, `0337996`, `030cb14` |
| The review: 17 findings | a fresh `claude -p` session, Claude Code 2.1.346, default model, Dec 14 | `review/REVIEW_RAW.md` (unedited), prompt in `review/REVIEW_PROMPT.txt` |
| The check of each review finding | Claude Code | `review/CHECKS.txt`, `review/REVIEW.md` |
| One fit judgment in the real run (0.1) | `claude-sonnet-5-5` via the JS3 scorer | `runs/20261212T093632Z/` |
| Drafts of README, SOURCES, FRICTIONAL and SIGNOFF, for my review | Claude Code | this commit |

Not used: no other library, dataset, website or person. No API key was used; `claude -p` ran under my Claude Code login.
