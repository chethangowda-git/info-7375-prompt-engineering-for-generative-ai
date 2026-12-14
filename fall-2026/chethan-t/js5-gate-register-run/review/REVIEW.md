# Review of the JS5 packet: findings and checks

## Executive summary

This records an outside review of the Job-Search Agent 5 packet. A fresh Claude session was given only the packet and the files it links to, and asked to find problems. Each problem it raised was then checked against the files. Read it to see which criticisms hold, and to give each one a verdict: genuine or false positive. That column is Chethan's: he gave his verdicts on Dec 14, 2026, typed in the Claude Code chat and written into the table by Claude Code.

- The reviewer raised **17 findings** (3 high, 10 medium, 4 low).
- Claude Code's check: **14 hold as stated, 2 hold in part (8, 10), and 1 is a false positive in effect** (finding 11: per-posting responses are never saved). See the table.
- The most serious: **Chethan's one approval cleared two postings the filter had rejected**, one of them an evaluation item the agent must skip, **and the gate acted on them** (finding 1). The gate also lets a simulated approval count if a real proposal is relabelled (finding 6). And this work edited a log file that students are told not to edit (finding 13).
- Of Chethan's 4 predictions, the reviewer **found 2 (3 and 4), found 1 in substance but not by name (1), and missed 1 as a finding (2)**.

## Run record

| | |
|---|---|
| Reviewer | fresh `claude -p`, Claude Code 2.1.346, default model (not pinned) |
| When (UTC) | 2026-12-14 01:24:11Z → 01:28:42Z, exit 0 ([REVIEW_RUN.txt](REVIEW_RUN.txt)) |
| Where | neutral folder `$TMPDIR/js5-review-neutral/`, outside the repo |
| Given | the packet and every file it links to, 52 files ([REVIEW_INPUTS.txt](REVIEW_INPUTS.txt), with sha256) |
| One deviation | the reviewer got `packet/09-audit-note.md` as the stub from `665dcdb`, **without Chethan's predictions**, so they could not steer it. Every other file was the committed version at `bac9e50`. |
| Tools | Read, Glob, Grep only; `--strict-mcp-config`, `--setting-sources project`, `--no-session-persistence`. The Read tool can open absolute paths outside the folder; the prompt told it not to, and its report says it did not (it lists `tests/` and `agent/` as unseen). |
| Prompt | [REVIEW_PROMPT.txt](REVIEW_PROMPT.txt) (neutral; Chethan's predictions not mentioned) |
| Raw output | [REVIEW_RAW.md](REVIEW_RAW.md), unedited; stderr ([REVIEW_STDERR.txt](REVIEW_STDERR.txt)) is a sign-in expiry warning only |
| Claude Code's checks | [CHECKS.txt](CHECKS.txt), run 2026-12-14T01:30:00Z, read-only |

## Findings

"Holds" means the files say what the reviewer says. Where the reviewer marked a point as its own judgment, the check covers only the factual part.

| # | Reviewer's finding | Sev. | Claude Code's check | Holds? | Chethan's verdict (genuine / false positive) |
|---|---|---|---|---|---|
| 1 | Chethan's one real approval cleared two filter-rejected postings (006928a3 = evaluation item 3, and a sales role) and the gate acted on them. | High | **Confirmed.** Decision record: `act`, both re-checks `verdict: rejected` (CHECKS F1). `decide()` refuses only if the verdict *changed*, never if it is not `relevant`. APPROVAL.md §4 says refuse if "a shortlisted posting fails a check". A rejected posting fails filter checks, so the gate's behavior is arguably a misreading of §4, and no test caught it. The demo picked "the first 2 live postings" by sort order. Claude Code's step-6 report did tell Chethan both were filter-rejected; the packet (05-gates) does not. | Yes | Genuine |
| 2 | The evaluation set has no must-keep items, so a filter that rejects everything also scores 7/7. Three of five real items were skipped only because they were gone; the live filter met just two real postings. | High | **Confirmed.** All 7 items are must-skip (APPROVAL §5). Items 1, 4, 5 were 404. Items 4 and 5 were judged on saved Nov 27 / Dec 4 text. JS3 rejected the one posting Chethan labelled relevant (8208410). | Yes | Genuine |
| 3 | The decision, the audit note and the sign-off are missing; no README, SOURCES or SIGNOFF is linked. | High | **Confirmed.** 09 and 10 are stubs on purpose. README.md, SOURCES.md and SIGNOFF.md do not exist in the folder yet (CHECKS F3). | Yes (known, still to do) | Genuine |
| 4 | The controlled failure took no risk: the evaluation had already seen 5831802's 404 at 09:36:13Z, before the prediction was committed at 09:37:52Z. The "independent" check is the same per-id API lookup. | Med | **Confirmed.** Evaluation re-check of item 1 at 09:36:13Z (CHECKS F4); prediction commit 09:37:52Z (CLAIMS F2). 06-premortem says the outcome was low-risk but not that the 404 had already been observed. JS4's sign-off says two signals from the same vendor's API are not independent. | Yes | Genuine |
| 5 | "Only Chethan can approve" is a string comparison; the proposal pre-fills the fingerprint, so typing it shows copying, not review. | Med | **Confirmed.** `core.py` compares the name; `proposal.md` prints the full approve command with the fingerprint. Chethan's decisions were run through Claude Code (FRICTIONAL 1). | Yes | Genuine |
| 6 | Relabelling a real proposal SYNTHETIC lets a SIMULATED approval count, because `label` is not in the fingerprint. | Med | **Confirmed by running it in memory:** REAL + SIMULATED → `refuse`; the same proposal relabelled SYNTHETIC + SIMULATED → `act` (CHECKS F6). The claim "the gate never lets a simulated approval count on a real shortlist" (05-gates) is too strong. | Yes | Genuine |
| 7 | The attention budget lets the model's fit score decide which 10 postings Chethan sees; there is no minimum score; never exercised. | Med | **Confirmed in code** (`_rank_key` sorts by fit). A posting with fit 0.1 was shortlisted. The over-10 path ran only in tests. The JS3 sign-off records the score disagreeing with Chethan on 8208410. | Yes | Genuine |
| 8 | "Not yet" and "someone else" never ran on real or evaluation data; they rest on unseen tests. | Med | **Partly.** True that no real or evaluation posting was deferred or escalated. But the tests exist and pass: 8 tests cover defer and escalate, including the register's case (CHECKS F8; 130 passed in `evidence/tests-…txt`). The reviewer could not see them because the packet does not link them. | In part | Genuine in part |
| 9 | The register omits posting text sent to Claude (Anthropic); 03 says the only network call is the board GET. | Med | **Confirmed.** The scorer sends posting text through `claude -p`, which is a network call to Anthropic. REGISTER "Never" says "the board APIs only"; 03 says "the only network call is the GET in `agent/fetch.py`" (CHECKS F9). Both are wrong. | Yes | Genuine |
| 10 | Unredacted JS4 data stays in the repo; deletion by "deleting the folders and committing" leaves git history; REGISTER omits `jobs/raw/`; the JS4 files probably hold the same emails. | Med | **Partly.** True: JS4's raw files are unredacted, git history keeps deleted files, REGISTER's storage column says `runs/, state/` only. **Not true:** JS4's six saved files contain 0 email addresses (CHECKS F10); the 4 emails were in postings that appeared after Dec 4. | In part | Genuine in part |
| 11 | The redaction covers only board-list responses; the 77 per-posting liveness responses go through unchanged JS4 code. | Med | **False positive in effect.** Liveness logs store only result, status and URL, never the body (CHECKS F11), and `gate.check` redacts before use. Only 02's wording ("runs on every board response") is too broad. | No (wording only) | False positive |
| 12 | E-Verify is never confirmed; labour-certification-style ads are not detected; the "Sr." gap; only 3 boards. | Med | **Confirmed as facts;** the risk is a judgment. The filter has no positive E-Verify check; escalation fires only on "does not use E-Verify". The "Sr." gap is in FILTER_NOTES. | Yes | Genuine |
| 13 | The packet edits and cites `logs/RUN_LOG.md`, which says "Students: do NOT edit this file … CI rejects PRs that modify this file"; RUN_LOG states the mutation claim as fact; branches are "not pushed". | Med | **Confirmed.** The header says so (CHECKS F13). Claude Code appended JS5 entries (`9958368`, `89ea737`), following AGENTS.md / SNICKERDOODLE.md, which say to log in `logs/RUN_LOG.md`. The two instructions conflict; SNICKERDOODLE says a conflict is a bug to be logged. The header points to `logs/runs/<term>-<github-handle>-<n>.md` instead. | Yes | Genuine |
| 14 | The gate's final re-check compares only title, URL and verdict; DSO patterns and must-know checks are not re-run before acting. | Low | **Confirmed in code** (`decide()` and `live_recheck`). | Yes | Genuine |
| 15 | The cited JS3 sign-off is dated "nov 25 2026" but describes events of 2026-11-26. | Low | **Confirmed** (CHECKS F15: line 47 vs lines 12 and 30). It was left as Chethan wrote it. | Yes | Genuine |
| 16 | The link check is shallow: the three JS4 PLAN anchors share the same phrases; the recovery-approval link passes on a field that undercuts its claim; JS1 checked only locally. | Low | **Confirmed** (CHECKS F16): the phrases are per target, so §1 and §4 content was only checked by heading. | Yes | Genuine |
| 17 | REGISTER's people/contest section is thin: GitHub-issue route but branches not pushed; recruiters missed by the redaction cannot contest; labels cite no real policy. | Low | **Confirmed** as written in REGISTER.md and RUN_LOG; whether it is thin is a judgment. | Yes | Genuine |

## Chethan's predictions: found or missed

| # | Chethan's prediction (summary) | Did the reviewer find it? |
|---|---|---|
| 1 | Claude wrote both the gate code and its tests, so a shared misunderstanding of APPROVAL.md would pass its own tests | **Found in substance, not by name.** The reviewer did not see the tests and never raised authorship. But finding 1 (and 14) is the kind of thing predicted: the gate does not refuse a filter-rejected posting, which APPROVAL §4 arguably requires, and no test caught it. |
| 2 | runs/, evaluation/, demos/, controlled-failure/ written outside the write policy | **Missed as a finding.** It appears only in the reviewer's closing line, among gaps "the packet is open about". |
| 3 | The gate trusts the typed name; name removal only after cue words | **Found.** Finding 5 (typed name); finding 17 and 10 (names the redaction misses). |
| 4 | The evaluation set is too easy; 7/7 looks better than the filter is | **Found, and sharper.** Finding 2: no must-keep items at all, three real items skipped only by 404, the live filter met two real postings. |

Findings the predictions did not anticipate: 1 (the approval acted on rejected postings), 6 (relabel bypass), 9 (posting text sent to Claude), 13 (the log-file rule), 4 (the 404 was seen before the prediction), 7, 11, 14, 15, 16, 17.
