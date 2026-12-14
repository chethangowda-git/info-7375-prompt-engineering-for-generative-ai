# Day 2: the two-day diff (Nov 27 → Dec 4, 2026)

## Executive summary

This note covers the agent's second real run (Dec 4, 2026) and compares its memory with the first run (Nov 27). The comparison covers 7 days, not 1, because work paused for a week. Read it for the memory part of the assignment: what changed, a posting memory called live that is now gone, and a stale write the memory rejected on its own.

What it found:
- **87 postings memory listed as live are gone.** Each one's own check returned HTTP 404, and none appears on today's board list.
- **11 postings are new, and 1 title changed.**
- **The version rule rejected a real stale write.** This happened during a normal run, not the planned premortem.
- **No posting was relevant on either day.**

The diff is not empty, so no SEEDED comparison was needed.

The size of the drop (HubSpot went from 141 postings to 64) is consistent across two separate signals: the posting's own 404 and its absence from the list. Whether a drop that large is believable is a human judgment, not something the run proves.

## Run record

- Day 1: `runs/20261127T075858Z/` (Nov 27, 07:58 UTC). Memory saved as version 2.
- Day 2: `runs/20261204T053325Z/` (Dec 4, 05:33 UTC), label "Day 2 (Dec 4, 2026)". Command: `python3 -m agent.run --label "Day 2 (Dec 4, 2026)"`. Exit 0.
- Budget used: network 179/200, `claude -p` 0/50, time 48.8 s / 600 s.
- Edges: 1→2, 2→3, 3→4, 4→5, 5→6, 6→done all pass. No flags. Not stopped.
- Memory: read version 2; watcher B saved v3; watcher A saved v4 after one merge. Files: `state/versions/v0003.json`, `v0004.json`, `state/writes.log`.
- Raw responses: `jobs/raw/*-20261204T053325Z.json`.
- Full diff: `runs/20261204T053325Z/diff.md` (memory v0002 → v0004).

## The diff

| Board | Day 1 list | Gone (own check 404) | Added | Day 2 list |
|---|---:|---:|---:|---:|
| HubSpot (Greenhouse) | 141 | 85 | 8 | 64 |
| Analytic Partners (Lever) | 22 | 2 | 1 | 21 |
| ATLAS SP (Greenhouse) | 0 (not confirmed) | 0 | 2 | 2 |
| **Total** | **163** | **87** | **11** | **87** |

Each row checks: Day 1 − gone + added = Day 2. The 87 in the last row is a coincidence. 87 are gone and 87 are listed today, but they are different postings.

Other changes: 1 title changed (HubSpot 8038099, "Business Development Representative - UKI" → "... - English Speaking (UKI and Nordilux)"). 0 verdicts changed, 0 locations changed, 0 removed from memory (gone postings stay in memory, marked gone).

The 8 new HubSpot postings are all Principal-level engineering roles. The JS3 filter rejected all of them, so "relevant" is 0 again.

ATLAS SP returned postings for the first time. On Nov 26 and Nov 27 it answered "200, 0 jobs", which the plan treats as "not confirmed" (counterexample B).

### Cross-check of the 87 (done after the run, from the saved files)

- 89 liveness rows say gone, all HTTP 404. That is 87 real postings plus the 2 fake control ids, which are supposed to be 404.
- 0 of the 87 gone postings appear in today's board list.
- So two signals agree: absent from the list, and 404 by id. The plan does not accept absence alone as gone.

## Fresh is not true: one example

**HubSpot 5831802, "Sales Manager, Small Business", Remote - USA.**

| When | What memory says | Source of that fact |
|---|---|---|
| Nov 27 (memory v0002) | status **live** | `GET boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5831802`, HTTP 200, "same id, has a title", checked 2026-11-27T07:59:30Z |
| Dec 4 (memory v0004) | status **gone** | same URL, **HTTP 404**, "404 for this posting id", checked 2026-12-04T05:33:48Z |

Until Dec 4, memory said this posting was live. The memory was fresh as of Nov 27, but by Dec 4 it was not true. Its title and location in v0004 still carry their Nov 27 fetch time, because no newer source exists for them. Each fact keeps its own source and time.

## A stale write rejected during a real run

From `state/writes.log` (Dec 4):

```
watcher B  save  expected 2  found 2  accepted  → v3
watcher A  save  expected 2  found 3  REJECTED  → stays v3
watcher A  save  expected 3  found 3  accepted (merge after stale write) → v4
```

The two watchers run at the same time and both read version 2. B saved first. A's save still expected version 2, so the rule refused it. A reloaded, merged once, and saved. On Day 1 the same failure was triggered on purpose (`evidence/premortem/`). Here nothing triggered it.

## SEEDED comparison

Not needed. The rule (PLAN.md v1.1 #29, v1.2) adds a SEEDED comparison against Nov 26 data only if the real diff is empty, and this one is not empty.
