# SOURCES: Job-Search Agent 4

## Executive summary

This lists everything JS4 was built from or relied on: my earlier agent, the repository's liveness rules, the public job-board interfaces, and what Claude contributed. Read it to trace any part of the work back to where it came from, and to see which parts were Claude's and which were mine.

In short, I wrote the plan and made every decision. Claude reviewed the plan in a separate session, then wrote the tests, the code, the evidence notes and these drafts under my instructions.

## From this repository

| Source | What it is | How JS4 used it |
|---|---|---|
| `fall-2026/chethan-t/js3-filter-tool-score/filter.py` v1.4 and `score/score.py` (branch `js3-chethan-t`) | my JS3 filter and scorer | **Loaded by path, unchanged** (`agent/js3.py`). sha256 recorded in every run: filter `b4b3d9da7674…`, scorer `a25e018ae511…`, the same on both days |
| `js3-filter-tool-score/collector/fetch.py`, `policy.py`, `config/boards.json` | my JS3 collector: host allow-list, GET only, no redirects | **Copied unchanged** to `agent/fetch.py`, `agent/policy.py`, `config/boards.json` (checked identical with `cmp`, commit `e798449`) |
| `scripts/ats/liveness-core.mjs` | the Reallocation Engine's liveness rules | **Rules ported** to `agent/liveness.py`: 404 and 410 mean gone; its English "expired" text patterns mean "cannot tell" |
| `SNICKERDOODLE.md`, `AGENTS.md` | the repository's rules | Followed: executive summaries, never inventing a number, labeling model judgments |
| `.claude/hooks/` | repository hooks (no-delete rule, conformance check) | Ran during the sessions |

## Course material

| Source | How used |
|---|---|
| `ASSIGNMENT.md`: info-7375 course repo, `assignments/assignment-js4-the-plan-the-evidence-and-the-memory.md` @ `408a8fa` | Copied unchanged (`12880c0`); the requirements and the sign-off format come from it |

## Public interfaces (read only, no login)

| Interface | URL pattern | Used for |
|---|---|---|
| Greenhouse Job Board API | `https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true` | posting lists for HubSpot (`hubspotjobs`) and ATLAS SP (`atlassp`) |
| Greenhouse Job Board API | `https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{id}` | each posting's own liveness check |
| Lever Postings API | `https://api.lever.co/v0/postings/analyticpartners?mode=json` | posting list for Analytic Partners |
| Lever Postings API | `https://api.lever.co/v0/postings/{board}/{id}` | each posting's own liveness check |

Raw responses are saved unchanged in `jobs/raw/`.

## Written or decided by me (Chethan)

| What | Where |
|---|---|
| PLAN.md v1, all of it, before any run | text given in `JS4_PROMPT.md`, committed `d90eb17` |
| The review instructions (harsh review, at least one counterexample) | `JS4_PROMPT.md`, step 1 |
| Every review verdict (accept, accept in part, reject); seven of them given late, on Dec 4 | `review/REVIEW.md`, `44946cc`; `JS4_PROMPT_2.md`; this Dec 4 commit |
| The counterexample chosen to change the plan (B, the "200, no jobs" board) | `JS4_PROMPT_2.md`, PLAN.md section 10 |
| What went into v1.1 and v1.2 | `JS4_PROMPT_2.md`, `JS4_PROMPT_3.md` |
| The budgets, the boards, the persona | PLAN.md section 5; JS3 |

## What Claude contributed (named per the course AI policy)

| Contribution | Model / tool | Where |
|---|---|---|
| The plan review: 37 numbered criticisms, including 5 counterexamples (A–E, items #31–35) | `claude -p`, Claude Code 2.1.332, fresh session in a neutral folder with no tools, Nov 27 | `review/REVIEW_RAW.md` (unedited), prompt in `review/REVIEW_PROMPT.txt` |
| The "check" column of REVIEW.md, and 2 findings the review missed (X1: posting URLs are off the allow-list; X2: ATLAS SP had 0 postings) | Claude Code (Claude Opus 5.5) | `review/REVIEW.md` |
| The wording of PLAN.md section 10 and the v1.1 and v1.2 change-log entries, from my instructions | Claude Code | `cd66fd9`, `6e098d9` |
| All tests (written before the agent code) | Claude Code | `e798449`, `0eb180c` |
| All agent code | Claude Code | `af6b537`, `0eb180c` |
| The evidence notes and demos (MATRIX, planted, injection, premortem, Day 2) | Claude Code | `27c2174`, `9a3b764` |
| Drafts of README, SOURCES, FRICTIONAL and SIGNOFF, for my review | Claude Code | this commit |
| One model judgment in the injection demo (fit 0.55 with and without the injected sentence) | `claude-sonnet-5-5` via the JS3 scorer, 2 calls | `evidence/injection/` |

Not used: no other library, dataset, website or person. No API key was used; `claude -p` ran under my Claude Code login.
