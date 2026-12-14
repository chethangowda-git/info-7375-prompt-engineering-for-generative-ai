# Run report: Day 1 (Nov 27, 2026) (20261127T075858Z)

## Executive summary

This is the report of one run of the job-search agent on 2026-11-27. It fetched 163 postings from 2 of 3 boards, filtered them for the persona, checked each claim it makes about them, and saved what it saw to its memory (version 0 → 2). Read it to see what is relevant, what the checks caught, and what the agent could not tell.

- 0 postings passed the filter, 163 were rejected, 0 could not be judged.
- 0 claim checks failed and are listed under *Flagged*; 314 came back *cannot tell*.
- 0 postings were reported live by a list or by memory but their own check said gone.
- This is the **first run (baseline)**: every posting is new to memory, so no "new" posting is reported as news.

- The premortem was triggered on purpose in this run: both watchers read the same memory version before either saved. See *Memory* for what happened.

## Run record

| | |
|---|---|
| Run id | 20261127T075858Z |
| Label | Day 1 (Nov 27, 2026) |
| Started / finished (UTC) | 2026-11-27T07:58:58Z / 2026-11-27T07:59:47Z |
| Memory | version 0 → 2 |
| Premortem trigger | True |
| Budget used | network 168/200, claude 0/50, seconds 49.0/600 |
| Filter | JS3 filter.py v1.4 sha256 b4b3d9da7674… |
| Scorer | JS3 score.py sha256 a25e018ae511… (B0, only for filter-relevant postings) |

## Boards

| Board | Watcher | Status | Postings | Board's own total | Note |
|---|---|---|---:|---:|---|
| atlassp | A | not_confirmed | 0 | 0 | HTTP 200 with no postings: not confirmed, not gone |
| hubspotjobs | A | collected | 141 | 141 |  |
| analyticpartners | B | collected | 22 | None |  |

## Counts

Recounted from `trace.jsonl`. The middle column is what `summary.json` claimed; a claimed number that does not equal the recount is dropped and flagged.

| Field | Recount | Summary claimed | Check |
|---|---:|---:|---|
| postings | 163 | 163 | pass |
| relevant | 0 | 0 | pass |
| rejected | 163 | 163 | pass |
| cannot_tell | 0 | 0 | pass |
| new | 163 | 163 | pass |
| by_board | {"analyticpartners": 22, "hubspotjobs": 141} | | pass |

## Checks

| Claim | pass | fail | cannot tell |
|---|---:|---:|---:|
| live | 163 | 0 | 0 |
| new | 0 | 0 | 163 |
| location | 163 | 0 | 0 |
| work_authorization | 162 | 0 | 1 |
| pay | 13 | 0 | 150 |
| remembered_live | 0 | 0 | 0 |

## Flagged

- No run-level flags.

Failed claim checks (0):

None.

## Relevant postings (0)

None passed all six filter checks.

## Work authorization: needs a human read (1)

FILTER.md check 5 found no exclusion phrase, but the text talks about sponsorship, visas, authorization or citizenship. The agent does not decide these.

| Posting | Title | Sentence |
|---|---|---|
| greenhouse:hubspotjobs:5990166 | Account Executive - Mid-Market (Remote) | Navigate complex, multi-stakeholder deals by coordinating across BDRs, Pre-Sales, executive sponsors, and product specialists |

## Memory

Read version 0; final version 2. Every write attempt this run, from `state/writes.log`:

| At | Writer | Attempt | Built from (expected) | On disk (found) | Result | Version after |
|---|---|---|---:|---:|---|---:|
| 2026-11-27T07:58:58Z | run 20261127T075858Z | create | None | None | accepted | 0 |
| 2026-11-27T07:59:46Z | run 20261127T075858Z watcher A | save | 0 | 0 | accepted | 1 |
| 2026-11-27T07:59:46Z | run 20261127T075858Z watcher B | save | 0 | 1 | rejected | 1 |
| 2026-11-27T07:59:46Z | run 20261127T075858Z watcher B | save | 1 | 1 | accepted | 2 |

Saves: `{"A": {"version": 1, "merged": false}, "B": {"version": 2, "merged": true}}`

## Diff

See `diff.md`. This compares two saved versions of the agent's memory of job postings. It shows which postings appeared, disappeared from memory, or changed status between them. 163 added, 0 removed, 0 changed status, 0 that memory listed as live are now gone by their own check.

## Control probes (deliberate break)

Posting ids that do not exist, sent to the real board APIs. The liveness rule must call them gone.

| URL | HTTP | Result | Outcome |
|---|---:|---|---|
| https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/1 | 404 | gone | as expected |
| https://api.lever.co/v0/postings/analyticpartners/00000000-0000-0000-0000-000000000000 | 404 | gone | as expected |

## Handoffs (edges)

| Edge | Condition | Result | Detail |
|---|---|---|---|
| 1->2 | memory parses and has an integer version N | pass | version 0, 0 remembered postings |
| 2->3 | each board has a posting list (every posting with id, title, URL; ids unique) or a not-collected / not-confirmed marker | pass | {"atlassp": "not_confirmed (0 postings, total 0)", "hubspotjobs": "collected (141 postings, total 141)", "analyticpartners": "collected (22 postings, total None)"} |
| 3->4 | set of (board, id) in == set out, no duplicates, every verdict in {relevant, rejected, cannot_tell} with its failed checks | pass | in 163, out 163, unique out 163 |
| 4->5 | every claim has a check result (pass / fail / cannot_tell) with a reason and a quote or HTTP status; the summary's numbers equal a recount of the trace file | pass | 815 claims, 815 checked, 0 malformed; summary recount: all equal |
| 5->6 | every accepted write had expected == found; final version == N + accepted writes; every remembered fact has board, URL and fetch time | pass | N=0, accepted writes 2, final version 2, records missing provenance: 0 |
| 6->done | report numbers equal a recount of trace.jsonl; every dropped claim and failed check appears under Flagged | pass | report counts equal the trace recount; all failed checks listed |

## Not checked by this run

- Whether a filter-rejected posting is in fact wrong for the persona (that is the label sheet's job, JS3).
- Pay outside USD, and pay stated only as text without a $ sign.
- Anything the posting says only in an image or attachment.
- Sponsorship: the check-5 phrase list both makes and (for exclusions) checks the claim; only the wider word scan is a different rule.
