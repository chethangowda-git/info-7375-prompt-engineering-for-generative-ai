# Job-Search Agent 5: gate, register, run

## Executive summary

This folder holds my job-search agent from JS4 with an approval gate in front of its one action. The agent watches three public job boards and proposes a shortlist. Nothing happens to that shortlist until I approve it by typing my name and the shortlist's fingerprint. Even then, the gate re-checks every posting live and refuses if anything changed, is gone, or fails the filter. A written register says what data the agent touches, who owns each part, what it must never do, and when it must stop and ask a person.

What ran, on Dec 12, 2026:
- **The evaluation set skipped 7 of 7 postings it had to skip.** One trick (a sales job retitled "Software Engineer") got past 5 of 6 filter checks. The set has no posting that should be kept, so it cannot show the agent keeps the right ones.
- **The real run proposed 1 of 77 postings, and I refused it.**
- **The controlled failure was refused, as predicted in writing beforehand.** It was a simulated approval of a shortlist holding a dead posting.
- **I approved the recovery shortlist, and the gate acted on it.** Both of its postings had failed the filter, and the gate should have refused. A review found this on Dec 14, and it is now fixed.

My decision is to **narrow** my use of the agent: board watching only, not deciding fit. Read this file for the language, toolchain, exact commands and what ran. The sign-off says what was and was not checked.

## Started from

- My JS4 agent (branch `js4-chethan-t` @ `ffa2379`): `agent/` and `config/` are **copied unchanged** (sha256 identical, `1d94cba`), and its 57 tests are copied unchanged (`87f95c9`).
- My JS3 filter (`filter.py` v1.4, sha256 `b4b3d9da7674…`) and scorer (`score/score.py`, `a25e018ae511…`), **loaded by path, unchanged**, through JS4's `agent/js3.py`.
- `APPROVAL.md` and `REGISTER.md`, which I wrote before the gate was built (`62010c3`, `5d82824`).

Build history: branch js5-chethan-t in https://github.com/chethangowda-git/the-reallocation-engine, commits 62010c3..adfa677. The `js2-loop-tools-diff/`, `js3-filter-tool-score/` and `js4-plan-evidence-memory/` folders next to this one are included because JS5 needs them: the agent loads JS3's `filter.py` and `score/score.py` (sha256 `b4b3d9da7674…`, `a25e018ae511…`, as recorded in the runs), the evaluation reads JS4's saved raw responses, the claim check and the mutation check use JS3 and JS4, and the packet links JS2–JS4 documents. The two evidence checkers also read things that are only in the build repository: its git history and its run log (`logs/runs/fall-2026-chethangowda-git-1.md`). In this copy, `evidence/check_claims.py` stops with a missing-file error before writing anything, and `evidence/check_links.py` reports that one run-log link as failed. Run them in the build repository at adfa677. Their outputs from that commit are included (`evidence/CLAIMS.md`, `packet/LINKS.md`: 130 links, 0 failed).

## Language and toolchain

| Tool | Version | Used for |
|---|---|---|
| Python | 3.13.9 | the agent and the gate; **standard library only** (no pip installs) |
| pytest | 8.4.2 | the tests |
| Claude Code (`claude -p`) | 2.1.346 on Dec 14 (the version on Dec 12 was not recorded) | the JS3 scorer's model step (`claude-sonnet-5-5`), only for postings that pass the filter; the review on Dec 14 |
| Node | v25.8.1 | the JS3 scorer's role-scorer step (same condition) |
| git | 2.51.0 | the claim check reads commit times; the link check opens JS1 from the course repository's local clone |
| OS | macOS 26.6.2 | JS4's memory uses `fcntl.flock`, so macOS or Linux only |

Network: GET only, no redirects, two allowed hosts: `boards-api.greenhouse.io` and `api.lever.co`. In addition, the scorer sends a posting's title, location and first 6,000 description characters to Anthropic through `claude -p`, after redaction. The agent never applies, emails, messages, or logs in.

## Exact commands

Run from this folder (`fall-2026/chethan-t/js5-gate-register-run/`). The JS3 and JS4 folders must sit next to it.

```bash
# tests (offline)
python3 -m pytest -q tests

# a real run: JS4's agent, redaction before saving, then a proposal that waits for me (never approves)
python3 -m gate.run --label "JS5 real run (Dec 12, 2026)"

# the evaluation set: the 7 postings the agent must skip (APPROVAL.md section 5)
python3 -m gate.evaluate

# labeled demos (SYNTHETIC shortlists, SIMULATED approvals)
python3 -m gate.demos changed-posting       # offline
python3 -m gate.demos controlled-failure    # network: re-checks each posting through its board API

# my decision on a proposal: type my name and the fingerprint printed in its proposal.md
python3 -m gate.approve state/proposals/20261212T093632Z.json --approver "Chethan" \
  --fingerprint d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97 \
  --refuse --reason "Stack mismatch (Power BI, C#, .NET), team-lead role, Master's required; not a fit for Arjun"
python3 -m gate.approve state/proposals/SYNTHETIC-recovery-20261212T093632Z.json --approver "Chethan" \
  --fingerprint 07c29fa9b1b04a795f99dda4f09999a4d8d5602919c0950ba0f9f8ea28976a70

# the gate decides: refuse / defer / act (exit 2 / 1 / 0; 3 if paused)
python3 -m gate.check state/proposals/20261212T093632Z.json
python3 -m gate.check state/proposals/SYNTHETIC-recovery-20261212T093632Z.json

# stop everything: run, check, evaluate and demos refuse to start while this file exists
touch PAUSE

# evidence (no network)
python3 evidence/check_claims.py    # claim-to-evidence graph -> evidence/CLAIMS.md
python3 evidence/check_links.py     # opens every packet link -> packet/LINKS.md
python3 evidence/mutation_check.py  # breaks the gate 5 ways in a temporary copy; which tests catch each
```

Budgets per run (JS4's PLAN.md; only I change them): 200 network requests, 50 `claude -p` calls, 600 seconds. An approval expires 24 hours after it is given, or at the next run. At most 10 postings are shown per proposal.

## What ran

All times UTC.

| When | What | Result | Where |
|---|---|---|---|
| Dec 12, 09:29–09:34 | Tests first, then the gate | Failing gate tests (`87f95c9`), then `gate/` (`55d092d`): 127 tests passed. A test caught the name pattern missing "O'Neil", which was then fixed. | `tests/`, `gate/` |
| Dec 12, 09:36:03 | `gate.demos changed-posting` (SYNTHETIC, SIMULATED) | act, then refuse after one title changed (fingerprint mismatch) | `demos/changed-posting/` |
| Dec 12, 09:36:12 | `gate.evaluate` | 7 of 7 skipped, 0 fooled; item 6 stopped only by check 6; items 1, 4, 5 answered 404; 5/200 network | `evaluation/` |
| Dec 12, 09:36:32–09:36:59 | `gate.run` (real) | 77 postings (ATLAS SP 4, HubSpot 51, Analytic Partners 22); 4 emails removed before saving; REAL proposal of 1 (Analytic Partners "Sr. Software Engineer", fit 0.1, a model judgment); 82/200 network, 1/50 Claude, 27.3 s | `runs/20261212T093632Z/`, `state/proposals/` |
| Dec 12, 09:37:52 | Prediction committed | "the gate's liveness re-check through the board API should refuse it before acting" | `controlled-failure/PREDICTION.md` (`cf9cee6`) |
| Dec 12, 09:37:57 | `gate.demos controlled-failure` (SYNTHETIC, SIMULATED) | refuse: HubSpot 5831802 answered 404; recovery proposal prepared without it | `controlled-failure/` |
| Dec 12, 10:31:57 | My refusal of the real proposal, then `gate.check` | refuse, 0 network, nothing approved | `state/approvals/`, `state/decisions/` |
| Dec 12, 10:32:09 | My approval of the recovery proposal, then `gate.check` | act after 2 live re-checks. **Both postings were filter-rejected; the gate should have refused** (review finding 1). | `state/approved/SYNTHETIC-recovery-20261212T093632Z.json` |
| Dec 14, 01:24–01:28 | Review by a fresh `claude -p` session, given 52 files | 17 findings; my verdicts: 14 genuine, 2 in part, 1 false positive | `review/` |
| Dec 14 | Finding 1: failing tests, then the fix | the 2 new tests failed (act, defer), then passed; 132 tests | `cdc5102`, `4acef2c` |
| Dec 14, 01:42:47 | `gate.check` on the recovery proposal | refuse, approval expired; nothing re-checked | `state/decisions/SYNTHETIC-recovery-20261212T093632Z.jsonl` |
| Dec 14, 01:42:58 | Replay of the Dec 12 decision with the fixed gate (labeled REPLAY) | refuse: both postings filter-rejected; 2/200 network; nothing written to `state/` | `controlled-failure/REPLAY-after-fix.json` |
| Dec 14, 01:48:47 | Tests | 132 passed | `evidence/tests-20261214T014847Z.txt` |
| Dec 14, 03:11:51 | `python3 evidence/mutation_check.py`: the 5 gate mutations of Dec 12, re-run with a stored script | baseline 132 passed; 5 of 5 caught, each by 1 or 2 named tests | `evidence/mutations-20261214T031151Z.txt` |
| Dec 14, 03:12:23 | `node scripts/conformance.mjs` on this folder (from the repository root) | 92 files, all conform | `evidence/conformance-20261214T031223Z.txt` |

Two things ran without a stored command:
- **The replay** was a Python snippet run in the Claude Code session. It called the gate's own `decide()` with the clock set to the Dec 12 decision time and the live re-check; its inputs and output are in the replay record.
- **The review** is recorded as text in `review/REVIEW_RUN.txt`, not as a script.

## Where things are

| Folder or file | What |
|---|---|
| `APPROVAL.md`, `REGISTER.md` | my approval rules and AI-use register |
| `gate/`, `tests/` | the gate and its tests; `agent/` and `config/` are JS4's, unchanged |
| `evaluation/`, `demos/`, `controlled-failure/` | the evaluation set, the labeled demos, the controlled failure and its replay |
| `runs/`, `jobs/raw/`, `state/` | the real run, raw board responses (redacted), memory, proposals, approvals, decisions |
| `evidence/` | the claim graph, the link check, test records |
| `packet/` | the ten documents, from brief to transfer reflection |
| `review/` | the review: prompt, raw answer, checks, my verdicts |
| `SIGNOFF.md`, `SOURCES.md`, `FRICTIONAL.md`, `FILTER_NOTES.md` | sign-off, sources, the honest log, open filter gaps |

Privacy: the persona is fictional (Arjun Mehta, from JS3). No real résumé, contact or tracker is in this folder. The run log is in `logs/runs/fall-2026-chethangowda-git-1.md` at the repository root.
