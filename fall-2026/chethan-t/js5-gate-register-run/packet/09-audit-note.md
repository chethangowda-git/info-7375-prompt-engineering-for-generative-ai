# 9. Audit note

## Executive summary

This records what I expected a reviewer to find, what the reviewer actually found, my verdict on each finding, and what a reviewer of that kind could never reach (the Gap Account). Read it to see which criticisms of this work hold and what was done about them.

- I wrote 4 predictions on Dec 13, before the review. A fresh Claude session, given only the packet and the files it links to, then raised 17 findings.
- My verdicts: 14 genuine, 2 genuine in part, 1 false positive.
- The most serious finding was that the gate acted on a shortlist whose two postings had both failed the filter. That is fixed. Two genuine findings are recorded as not fixed: the evaluation set has no postings that should be kept, and a relabelled real shortlist lets a simulated approval count.
- The reviewer found 2 of my predictions, found 1 in substance, and missed 1.
- The Gap Account names five things a Claude reviewer could never reach, from whether these jobs are worth applying to, to whether I understand my own agent.

## 1. My predictions (before the review)

Written by Chethan on Dec 13, 2026, before the review ran. Reviewer chosen: a fresh Claude given only the packet.

1. Claude wrote both the gate code and its tests, so a shared misunderstanding of
   APPROVAL.md would pass its own tests.
2. runs/, evaluation/, demos/ and controlled-failure/ are written outside the write
   policy, which only covers state/ and jobs/.
3. The gate trusts the typed name "Chethan" and can't verify who typed it, and name
   removal only catches names after cue words like "Recruiter:".
4. The evaluation set is too easy: most items already failed several checks, and
   item 6 nearly passed, so the 7/7 skip rate looks better than the filter really is.

## 2. The review

| | |
|---|---|
| Reviewer | a fresh `claude -p` session (Claude Code 2.1.346, default model), not a classmate or a TA |
| When | Dec 14, 2026, 01:24:11Z to 01:28:42Z (UTC) |
| Given | 52 files: the packet and every file it links to, copied into a folder outside the repository ([list with sha256](../review/REVIEW_INPUTS.txt)). This note was given as the stub without my predictions, so they could not steer it. |
| Tools | read, search and list files only; it ran no code and opened no website |
| Prompt | [REVIEW_PROMPT.txt](../review/REVIEW_PROMPT.txt) |
| Its answer | [REVIEW_RAW.md](../review/REVIEW_RAW.md), saved unedited |
| Findings, checks and verdicts | [the findings table in REVIEW.md](../review/REVIEW.md#findings). Claude Code checked each finding against the files ([CHECKS.txt](../review/CHECKS.txt)); the verdict column is mine. |

## 3. My verdicts and my predictions

My verdicts, given on Dec 14, 2026, typed in the Claude Code chat and written into [REVIEW.md](../review/REVIEW.md#findings):

- **Genuine (14):** every finding that holds as stated: 1, 2, 3, 4, 5, 6, 7, 9, 12, 13, 14, 15, 16, 17.
- **Genuine in part (2):** 8 and 10.
- **False positive (1):** 11.

| # | Finding (short) | My verdict | What was done |
|---|---|---|---|
| 1 | The gate acted on two postings the filter had rejected | Genuine | **Fixed.** Failing tests first (`cdc5102`), then the fix (`4acef2c`). A labelled replay of the Dec 12 decision with the fixed gate refused both postings. |
| 2 | The evaluation set has no postings that should be kept | Genuine | **Not fixed** (FRICTIONAL 14) |
| 3 | No decision, audit note, README, SOURCES or SIGNOFF | Genuine | Answered by this note and the decision (10), written Dec 14, and by [README.md](../README.md), [SOURCES.md](../SOURCES.md) and [SIGNOFF.md](../SIGNOFF.md), drafted Dec 14 and linked from the brief. I signed SIGNOFF on Dec 14. |
| 4 | The controlled failure's 404 had already been seen before the prediction | Genuine | No change |
| 5 | "Only Chethan can approve" is a string comparison | Genuine | No change |
| 6 | A real shortlist relabelled SYNTHETIC lets a simulated approval count | Genuine | The packet's wording (`887ad38`) and the `gate/approve.py` docstring corrected. **The bypass is not fixed** (FRICTIONAL 13) |
| 7 | The fit score decides which 10 postings I see | Genuine | No change |
| 8 | "Not yet" and "someone else" never ran on real data | Genuine in part | No change |
| 9 | The register left out posting text sent to Anthropic | Genuine | REGISTER.md and the action-surface map updated (`eae0e49`) |
| 10 | Unredacted JS4 data stays in the repository | Genuine in part | No change |
| 11 | Per-posting responses are not redacted | False positive | None |
| 12 | E-Verify never confirmed; "Sr." gap; only 3 boards | Genuine | No change |
| 13 | The work edited a log file students must not edit | Genuine | Entries moved to the student run-log file (`f5913ae`) |
| 14 | The final re-check does not re-run the DSO and must-know checks | Genuine | No change |
| 15 | The JS3 sign-off's date is a day off | Genuine | No change (left as I wrote it) |
| 16 | The link check is shallow | Genuine | No change |
| 17 | The people and contest section of the register is thin | Genuine | No change |

How my predictions compared with the findings (the found/missed reading is Claude Code's, in [REVIEW.md](../review/REVIEW.md#chethans-predictions-found-or-missed)):

| # | My prediction | Found? |
|---|---|---|
| 1 | Claude wrote the code and the tests, so a shared misreading would pass | **Found in substance, not by name.** The reviewer never saw the tests. But finding 1 is exactly this: APPROVAL.md §4 says a shortlisted posting that fails a check is refused, the gate did not refuse filter-rejected postings, and all 130 tests passed. |
| 2 | runs/, evaluation/, demos/, controlled-failure/ are written outside the write policy | **Missed** as a finding; it appears only in the review's closing line, among gaps the packet is open about |
| 3 | The gate trusts the typed name; name removal works only after cue words | **Found** (findings 5, 10, 17) |
| 4 | The evaluation set is too easy | **Found, and sharper** (finding 2: no postings that should be kept at all) |

The predictions did not anticipate findings 4, 6, 7, 9, 11 and 13 to 17. Finding 1 matched prediction 1 in kind, not as a concrete case.

## 4. Gap Account

A Claude reviewer could never reach:

1. **Real-world judgment:** whether these jobs are worth applying to. Only I and the job market can say.
2. **Anything outside the files:** it saw only the 52 copies, never ran the code, opened the live boards, or saw my browser check.
3. **Independence from the builder:** the same model family wrote the code and reviewed it, so they can share blind spots.
4. **Policy and legal questions:** whether a role is OK on OPT, or whether the boards' terms allow this use. Those need the DSO or a person.
5. **Whether I understand my own agent:** a reviewer can check documents, not what's in my head.

## Inputs a reviewer would start from

[The packet brief](01-brief.md) · [the claim graph](../evidence/CLAIMS.md) · [FRICTIONAL.md](../FRICTIONAL.md) · [FILTER_NOTES.md](../FILTER_NOTES.md)
