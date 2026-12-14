# Run report: JS5 real run (Dec 12, 2026) (20261212T093632Z)

## Executive summary

This is the report of one run of the job-search agent on 2026-12-12. It fetched 77 postings from 3 of 3 boards, filtered them for the persona, checked each claim it makes about them, and saved what it saw to its memory (version 0 → 2). Read it to see what is relevant, what the checks caught, and what the agent could not tell.

- 1 postings passed the filter, 76 were rejected, 0 could not be judged.
- 1 claim checks failed and are listed under *Flagged*; 141 came back *cannot tell*.
- 0 postings were reported live by a list or by memory but their own check said gone.
- This is the **first run (baseline)**: every posting is new to memory, so no "new" posting is reported as news.

## Run record

| | |
|---|---|
| Run id | 20261212T093632Z |
| Label | JS5 real run (Dec 12, 2026) |
| Started / finished (UTC) | 2026-12-12T09:36:32Z / 2026-12-12T09:36:59Z |
| Memory | version 0 → 2 |
| Premortem trigger | False |
| Budget used | network 82/200, claude 1/50, seconds 27.3/600 |
| Filter | JS3 filter.py v1.4 sha256 b4b3d9da7674… |
| Scorer | JS3 score.py sha256 a25e018ae511… (B0, only for filter-relevant postings) |

## Boards

| Board | Watcher | Status | Postings | Board's own total | Note |
|---|---|---|---:|---:|---|
| atlassp | A | collected | 4 | 4 |  |
| hubspotjobs | A | collected | 51 | 51 |  |
| analyticpartners | B | collected | 22 | None |  |

## Counts

Recounted from `trace.jsonl`. The middle column is what `summary.json` claimed; a claimed number that does not equal the recount is dropped and flagged.

| Field | Recount | Summary claimed | Check |
|---|---:|---:|---|
| postings | 77 | 77 | pass |
| relevant | 1 | 1 | pass |
| rejected | 76 | 76 | pass |
| cannot_tell | 0 | 0 | pass |
| new | 77 | 77 | pass |
| by_board | {"atlassp": 4, "hubspotjobs": 51, "analyticpartners": 22} | | pass |

## Checks

| Claim | pass | fail | cannot tell |
|---|---:|---:|---:|
| live | 77 | 0 | 0 |
| new | 0 | 0 | 77 |
| location | 76 | 1 | 0 |
| work_authorization | 73 | 0 | 4 |
| pay | 17 | 0 | 60 |
| remembered_live | 0 | 0 | 0 |

## Flagged

- No run-level flags.

Failed claim checks (1):

| Posting | Title | Claim | Claimed | Why the check failed | Evidence |
|---|---|---|---|---|---|
| greenhouse:hubspotjobs:8391693 | Director, Trust Operations  | location | US | second location field DISAGREES with the main field | offices=Flex - Cambridge, Massachusetts |

## Relevant postings (1)

| Posting | Title | Location | Fit (model judgment) |
|---|---|---|---|
| lever:analyticpartners:b2c6a04c-e8fe-4caf-ba40-0d4b3db809fb | Sr. Software Engineer | New York, New York, United States | 0.1 — The role is a senior, team-lead position centered on Power BI/DAX, Python/Flask… |

## Work authorization: needs a human read (4)

FILTER.md check 5 found no exclusion phrase, but the text talks about sponsorship, visas, authorization or citizenship. The agent does not decide these.

| Posting | Title | Sentence |
|---|---|---|
| greenhouse:atlassp:5315225007 | Associate, Financial Reporting | The firm and its affiliates do not discriminate in employment because of race, color, religion, gender, national origin, veteran status, disability, age, citizenship, marital or domestic/civil partne… |
| greenhouse:atlassp:5322199007 | Global Business Services – Complex Transaction Le… | The firm and its affiliates do not discriminate in employment because of race, color, religion, gender, national origin, veteran status, disability, age, citizenship, marital or domestic/civil partne… |
| greenhouse:atlassp:5318247007 | Global Business Services - Consumer & Commercial … | The firm and its affiliates do not discriminate in employment because of race, color, religion, gender, national origin, veteran status, disability, age, citizenship, marital or domestic/civil partne… |
| greenhouse:atlassp:5303444007 | Summer 2028 ASPire Origination Internship | Research prospective clients, sponsors, asset classes and market developments to help the team identify and understand potential financing and advisory opportunities. |

## Memory

Read version 0; final version 2. Every write attempt this run, from `state/writes.log`:

| At | Writer | Attempt | Built from (expected) | On disk (found) | Result | Version after |
|---|---|---|---:|---:|---|---:|
| 2026-12-12T09:36:32Z | run 20261212T093632Z | create | None | None | accepted | 0 |
| 2026-12-12T09:36:59Z | run 20261212T093632Z watcher B | save | 0 | 0 | accepted | 1 |
| 2026-12-12T09:36:59Z | run 20261212T093632Z watcher A | save | 0 | 1 | rejected | 1 |
| 2026-12-12T09:36:59Z | run 20261212T093632Z watcher A | save | 1 | 1 | accepted | 2 |

Saves: `{"B": {"version": 1, "merged": false}, "A": {"version": 2, "merged": true}}`

## Diff

See `diff.md`. This compares two saved versions of the agent's memory of job postings. It shows which postings appeared, disappeared from memory, or changed status between them. 77 added, 0 removed, 0 changed status, 0 that memory listed as live are now gone by their own check.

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
| 2->3 | each board has a posting list (every posting with id, title, URL; ids unique) or a not-collected / not-confirmed marker | pass | {"atlassp": "collected (4 postings, total 4)", "hubspotjobs": "collected (51 postings, total 51)", "analyticpartners": "collected (22 postings, total None)"} |
| 3->4 | set of (board, id) in == set out, no duplicates, every verdict in {relevant, rejected, cannot_tell} with its failed checks | pass | in 77, out 77, unique out 77 |
| 4->5 | every claim has a check result (pass / fail / cannot_tell) with a reason and a quote or HTTP status; the summary's numbers equal a recount of the trace file | pass | 385 claims, 385 checked, 0 malformed; summary recount: all equal |
| 5->6 | every accepted write had expected == found; final version == N + accepted writes; every remembered fact has board, URL and fetch time | pass | N=0, accepted writes 2, final version 2, records missing provenance: 0 |
| 6->done | report numbers equal a recount of trace.jsonl; every dropped claim and failed check appears under Flagged | pass | report counts equal the trace recount; all failed checks listed |

## Not checked by this run

- Whether a filter-rejected posting is in fact wrong for the persona (that is the label sheet's job, JS3).
- Pay outside USD, and pay stated only as text without a $ sign.
- Anything the posting says only in an image or attachment.
- Sponsorship: the check-5 phrase list both makes and (for exclusions) checks the claim; only the wider word scan is a different rule.
