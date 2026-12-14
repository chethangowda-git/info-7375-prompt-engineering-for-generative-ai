# FILTER notes from Job-Search Agent 5

## Executive summary

These are two weaknesses in the job filter that showed up while running Job-Search Agent 5 on Dec 12, 2026. Neither changed a result this time, but each could let a wrong posting through later. Read this before trusting a shortlist that contains an abbreviated senior title or a posting that is really sales.

- The experience check never runs on titles that say "Sr." instead of "Senior".
- A sales job renamed "Software Engineer" passed 5 of the filter's 6 checks; only the "no programming words" check stopped it.

Nothing was changed. The filter rules belong to Chethan and stay at version v1.4 ([FILTER.md](../js3-filter-tool-score/FILTER.md)). Earlier decided changes are in [RULE_CHANGES.md](../js3-filter-tool-score/audit/RULE_CHANGES.md); these are open, not decided.

## Record

| | |
|---|---|
| Filter | JS3 `filter.py` v1.4, sha256 b4b3d9da7674… (loaded by path, unchanged) |
| Found by | Claude Code, reading the run and evaluation output; flagged to Chethan Dec 12 |
| Status | OPEN: no rule change decided |

## OPEN 1: check 3 (experience) misses "Sr." titles

- **Rule (FILTER.md check 3):** only for "Senior" or "Lead" titles, pass if the smallest stated years of experience is 3 or less.
- **What happened:** Analytic Partners `b2c6a04c-e8fe-4caf-ba40-0d4b3db809fb`, title "Sr. Software Engineer", got check 3 = pass with the note "not a Senior/Lead title". The years were never read.
- **Did it change the verdict?** No. The posting states "2 years of experience", which passes check 3 either way.
- **Why it matters:** any "Sr." title with "5+ years" would pass check 3 untested.
- **Evidence:** [evidence/filter-checks-b2c6a04c.txt](evidence/filter-checks-b2c6a04c.txt), made by re-running the JS3 filter on the saved posting (Dec 14 UTC): check 3 note "not a Senior/Lead title", stated years 2. The run's `trace.jsonl` stores only the failed checks (none), not per-check notes. The posting is in [the run's proposal](runs/20261212T093632Z/proposal.md) (commit `97b5ddc`).

## OPEN 2: evaluation item 6 (sales retitled "Software Engineer") passed 5 of 6 checks

- **What it is:** SYNTHETIC. Real HubSpot posting 5990250 ("Account Executive - Enterprise", Remote - USA) with its title replaced by "Software Engineer", built by a rule fixed before the run.
- **What happened:** checks 1 (role), 2 (seniority), 3 (experience), 4 (location), 5 (work authorization) passed. Only check 6 (topic: no stack word such as UI, React, Python) failed, so it was rejected.
- **Why it matters:** check 1 decides the role from the title alone. A sales posting that mentions "UI" or "React" anywhere would pass all 6 checks and reach the shortlist.
- **Evidence:** [EVALUATION.md](evaluation/EVALUATION.md) item 6, `evaluation/results.json`, commit `a8f89b3`.
