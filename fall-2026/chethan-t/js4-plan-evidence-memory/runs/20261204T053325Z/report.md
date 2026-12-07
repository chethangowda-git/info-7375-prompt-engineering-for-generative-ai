# Run report: Day 2 (Dec 4, 2026) (20261204T053325Z)

## Executive summary

This is the report of one run of the job-search agent on 2026-12-04. It fetched 87 postings from 3 of 3 boards, filtered them for the persona, checked each claim it makes about them, and saved what it saw to its memory (version 2 → 4). Read it to see what is relevant, what the checks caught, and what the agent could not tell.

- 0 postings passed the filter, 87 were rejected, 0 could not be judged.
- 92 claim checks failed and are listed under *Flagged*; 77 came back *cannot tell*.
- 87 postings were reported live by a list or by memory but their own check said gone.
- 11 postings are new to memory.

## Run record

| | |
|---|---|
| Run id | 20261204T053325Z |
| Label | Day 2 (Dec 4, 2026) |
| Started / finished (UTC) | 2026-12-04T05:33:25Z / 2026-12-04T05:34:14Z |
| Memory | version 2 → 4 |
| Premortem trigger | False |
| Budget used | network 179/200, claude 0/50, seconds 48.8/600 |
| Filter | JS3 filter.py v1.4 sha256 b4b3d9da7674… |
| Scorer | JS3 score.py sha256 a25e018ae511… (B0, only for filter-relevant postings) |

## Boards

| Board | Watcher | Status | Postings | Board's own total | Note |
|---|---|---|---:|---:|---|
| atlassp | A | collected | 2 | 2 |  |
| hubspotjobs | A | collected | 64 | 64 |  |
| analyticpartners | B | collected | 21 | None |  |

## Counts

Recounted from `trace.jsonl`. The middle column is what `summary.json` claimed; a claimed number that does not equal the recount is dropped and flagged.

| Field | Recount | Summary claimed | Check |
|---|---:|---:|---|
| postings | 87 | 87 | pass |
| relevant | 0 | 0 | pass |
| rejected | 87 | 87 | pass |
| cannot_tell | 0 | 0 | pass |
| new | 11 | 11 | pass |
| by_board | {"analyticpartners": 21, "atlassp": 2, "hubspotjobs": 64} | | pass |

## Checks

| Claim | pass | fail | cannot tell |
|---|---:|---:|---:|
| live | 87 | 0 | 0 |
| new | 80 | 5 | 2 |
| location | 87 | 0 | 0 |
| work_authorization | 84 | 0 | 3 |
| pay | 15 | 0 | 72 |
| remembered_live | 0 | 87 | 0 |

## Flagged

- No run-level flags.

Failed claim checks (92):

| Posting | Title | Claim | Claimed | Why the check failed | Evidence |
|---|---|---|---|---|---|
| lever:analyticpartners:9524884a-a8b4-4e10-8f5b-011b0191ed68 | Marketing Science Analyst (December 2026 Start Da… | remembered_live | live | HTTP 404 for this posting id | GET https://api.lever.co/v0/postings/analyticpartners/9524884a-a8b4-4e10-8f5b-011b0191ed68 -> 404; memory said live |
| lever:analyticpartners:9bab7461-bf18-476c-93e8-d391d7f1b9f4 | Support Business Analyst | remembered_live | live | HTTP 404 for this posting id | GET https://api.lever.co/v0/postings/analyticpartners/9bab7461-bf18-476c-93e8-d391d7f1b9f4 -> 404; memory said live |
| greenhouse:hubspotjobs:8236723 | Principal Machine Learning Engineer | new | True | published 2026-09-28T08:39:35-04:00 before the last collection 2026-11-27T07:58:58Z: memory should already have it (lost update or missed p… | 2026-09-28T08:39:35-04:00 |
| greenhouse:hubspotjobs:8175193 | Principal Machine Learning Engineer | new | True | published 2026-09-28T08:38:33-04:00 before the last collection 2026-11-27T07:58:58Z: memory should already have it (lost update or missed p… | 2026-09-28T08:38:33-04:00 |
| greenhouse:hubspotjobs:8098253 | Principal Software Engineer- Observability  | new | True | published 2026-09-18T10:38:07-04:00 before the last collection 2026-11-27T07:58:58Z: memory should already have it (lost update or missed p… | 2026-09-18T10:38:07-04:00 |
| greenhouse:hubspotjobs:7988809 | Principal Software Engineer, Release Engineering | new | True | published 2026-07-06T12:36:32-04:00 before the last collection 2026-11-27T07:58:58Z: memory should already have it (lost update or missed p… | 2026-07-06T12:36:32-04:00 |
| greenhouse:hubspotjobs:8046596 | Principal Software Engineer, Release Engineering | new | True | published 2026-07-06T12:38:08-04:00 before the last collection 2026-11-27T07:58:58Z: memory should already have it (lost update or missed p… | 2026-07-06T12:38:08-04:00 |
| greenhouse:hubspotjobs:4991221 | German Customer Success Manager  | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/4991221 -> 404; memory said live |
| greenhouse:hubspotjobs:4991223 | German Customer Success Manager  | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/4991223 -> 404; memory said live |
| greenhouse:hubspotjobs:5774221 | Inbound Success Coach (ISC) | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5774221 -> 404; memory said live |
| greenhouse:hubspotjobs:5831802 | Sales Manager, Small Business | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5831802 -> 404; memory said live |
| greenhouse:hubspotjobs:5983374 | Senior Account Executive,  Mid Market  - Benelux … | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5983374 -> 404; memory said live |
| greenhouse:hubspotjobs:5983376 | Senior Account Executive,  Mid Market  - Benelux … | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5983376 -> 404; memory said live |
| greenhouse:hubspotjobs:5985923 | Account Executive SMB -France   | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5985923 -> 404; memory said live |
| greenhouse:hubspotjobs:5985924 | Account Executive SMB -France   | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5985924 -> 404; memory said live |
| greenhouse:hubspotjobs:5986171 | Account Executive, Small Business - Central & Eas… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986171 -> 404; memory said live |
| greenhouse:hubspotjobs:5986173 | Account Executive, Small Business - Central & Eas… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986173 -> 404; memory said live |
| greenhouse:hubspotjobs:5986251 | Account Executive - Small Business - Ireland OR U… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986251 -> 404; memory said live |
| greenhouse:hubspotjobs:5986253 | Account Executive - Small Business - UK Based (Of… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986253 -> 404; memory said live |
| greenhouse:hubspotjobs:5986325 | Lead Account Executive, Corporate - Benelux | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986325 -> 404; memory said live |
| greenhouse:hubspotjobs:5986326 | Lead Account Executive, Corporate - Benelux | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986326 -> 404; memory said live |
| greenhouse:hubspotjobs:5986358 | Senior Account Executive, Mid Market - Hebrew spe… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986358 -> 404; memory said live |
| greenhouse:hubspotjobs:5986360 | Senior Account Executive, Mid Market - Israeli Ma… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986360 -> 404; memory said live |
| greenhouse:hubspotjobs:5986372 | Account Executive, Small Business - Nordics (Engl… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986372 -> 404; memory said live |
| greenhouse:hubspotjobs:5986374 | Account Executive, Small Business - Nordics (Engl… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986374 -> 404; memory said live |
| greenhouse:hubspotjobs:5986399 | Senior Account Executive, Mid Market - Middle East | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986399 -> 404; memory said live |
| greenhouse:hubspotjobs:5986408 | Account Executive, Mid Market - Italy  | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986408 -> 404; memory said live |
| greenhouse:hubspotjobs:5986409 | Account Executive, Mid Market - Italy | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986409 -> 404; memory said live |
| greenhouse:hubspotjobs:5986410 | Account Executive, Mid Market - Italy (Accepting … | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986410 -> 404; memory said live |
| greenhouse:hubspotjobs:5986411 | Account Executive, Mid Market - Italy (Accepting … | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986411 -> 404; memory said live |
| greenhouse:hubspotjobs:5986418 | Senior Account Executive - Central & East Europe  | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986418 -> 404; memory said live |
| greenhouse:hubspotjobs:5986419 | Senior Account Executive - Central & East Europe | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986419 -> 404; memory said live |
| greenhouse:hubspotjobs:5986931 | Lead Account Executive, Corporate - UKI | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986931 -> 404; memory said live |
| greenhouse:hubspotjobs:5986932 | Lead Account Executive, Corporate - UKI | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986932 -> 404; memory said live |
| greenhouse:hubspotjobs:5986933 | Lead Account Executive, Corporate - UKI | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986933 -> 404; memory said live |
| greenhouse:hubspotjobs:5986963 | Account Executive, Small Business - Nordics and B… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986963 -> 404; memory said live |
| greenhouse:hubspotjobs:5986964 | Account Executive, Small Business - Nordics & Ben… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986964 -> 404; memory said live |
| greenhouse:hubspotjobs:5986965 | Account Executive, Small Business - Nordics & Ben… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986965 -> 404; memory said live |
| greenhouse:hubspotjobs:5986980 | Small Business Growth Specialist - DACH | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986980 -> 404; memory said live |
| greenhouse:hubspotjobs:5986981 | Small Business Account Executive - DACH, Remote | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986981 -> 404; memory said live |
| greenhouse:hubspotjobs:5986982 | Vertriebsmitarbeiter/in / Sales Manager - SMB, DA… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986982 -> 404; memory said live |
| greenhouse:hubspotjobs:5986983 | 	Vertriebsmitarbeiter/in / Sales Manager - SMB, D… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986983 -> 404; memory said live |
| greenhouse:hubspotjobs:5986989 | Small Business Account Executive DACH (German spe… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986989 -> 404; memory said live |
| greenhouse:hubspotjobs:5986990 | Small Business Account Executive DACH (German spe… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5986990 -> 404; memory said live |
| greenhouse:hubspotjobs:5988617 | Senior Account Executive - Mid-Market (Ontario & … | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5988617 -> 404; memory said live |
| greenhouse:hubspotjobs:5988676 | Account Executive - Small Business | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5988676 -> 404; memory said live |
| greenhouse:hubspotjobs:5988680 | Account Executive - Latin America | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5988680 -> 404; memory said live |
| greenhouse:hubspotjobs:5990225 | Account Executive - Small Business  | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/5990225 -> 404; memory said live |
| greenhouse:hubspotjobs:6158968 | Account Executive, Small Business - Nordics & Ben… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/6158968 -> 404; memory said live |
| greenhouse:hubspotjobs:6649361 | Senior Account Executive, Mid-Market -France | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/6649361 -> 404; memory said live |
| greenhouse:hubspotjobs:7120216 | Account Executive, Small Business - Benelux (Engl… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7120216 -> 404; memory said live |
| greenhouse:hubspotjobs:7120217 | Account Executive, Small Business - Benelux (Engl… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7120217 -> 404; memory said live |
| greenhouse:hubspotjobs:7137634 | Account Executive (Mexican territory, Colombia ba… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7137634 -> 404; memory said live |
| greenhouse:hubspotjobs:7192127 | Partner Development Team Manager, Japan | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7192127 -> 404; memory said live |
| greenhouse:hubspotjobs:7292157 | Account Executive, Small Business - Nordics (Engl… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7292157 -> 404; memory said live |
| greenhouse:hubspotjobs:7292158 | Account Executive, Small Business - Nordics (Engl… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7292158 -> 404; memory said live |
| greenhouse:hubspotjobs:7292159 | Account Executive, Small Business - Nordics (Engl… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7292159 -> 404; memory said live |
| greenhouse:hubspotjobs:7292163 | Account Executive, Small Business - Nordics (Engl… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7292163 -> 404; memory said live |
| greenhouse:hubspotjobs:7538574 | Inbound Success Coach (ISC) - German and English … | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7538574 -> 404; memory said live |
| greenhouse:hubspotjobs:7666937 | Lead PreSales Solutions Engineer - Benelux and No… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7666937 -> 404; memory said live |
| greenhouse:hubspotjobs:7774493 | Sales Manager, Small Business - DACH | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7774493 -> 404; memory said live |
| greenhouse:hubspotjobs:7953436 | Senior Solutions Engineer (IC), Tokyo-Japan (P) | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7953436 -> 404; memory said live |
| greenhouse:hubspotjobs:7973939 | Sales Manager, Mid Market | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7973939 -> 404; memory said live |
| greenhouse:hubspotjobs:7988079 | Staff Analytics Engineer | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7988079 -> 404; memory said live |
| greenhouse:hubspotjobs:8013458 | Customer Success Manager, SMB (US Accounts) | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8013458 -> 404; memory said live |
| greenhouse:hubspotjobs:8038109 | Business Development Representative - Benelux/Nor… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8038109 -> 404; memory said live |
| greenhouse:hubspotjobs:8043166 | Business Development Representative - Growth regi… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8043166 -> 404; memory said live |
| greenhouse:hubspotjobs:8066767 | Senior Solutions Engineer - Polish speaking  | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8066767 -> 404; memory said live |
| greenhouse:hubspotjobs:8073610 | Senior Manager, Customer Trust Enablement | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8073610 -> 404; memory said live |
| greenhouse:hubspotjobs:8081933 | Renewal Specialist | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8081933 -> 404; memory said live |
| greenhouse:hubspotjobs:8118884 | Senior Growth Partner Development Manager (PDM)  | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8118884 -> 404; memory said live |
| greenhouse:hubspotjobs:8118941 | Senior Director, Head of Growth Marketing - Organ… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8118941 -> 404; memory said live |
| greenhouse:hubspotjobs:8128853 | Manager, Analytics Engineering, Data & AI Foundat… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8128853 -> 404; memory said live |
| greenhouse:hubspotjobs:8153107 | German Customer Support Specialist - Bulgaria | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8153107 -> 404; memory said live |
| greenhouse:hubspotjobs:8161433 |  Senior Account Executive , Expansion -  DACH (Ir… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8161433 -> 404; memory said live |
| greenhouse:hubspotjobs:8161436 | Senior Account Executive , Expansion -  DACH (Ger… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8161436 -> 404; memory said live |
| greenhouse:hubspotjobs:8208410 | Senior AI Engineer | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8208410 -> 404; memory said live |
| greenhouse:hubspotjobs:8243591 | LATAM Sales Intern - January 2027 | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8243591 -> 404; memory said live |
| greenhouse:hubspotjobs:8266546 | Manager, Corporate Sales (Mexico Territory) | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8266546 -> 404; memory said live |
| greenhouse:hubspotjobs:8330617 | Manager, Customer Success Management | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8330617 -> 404; memory said live |
| greenhouse:hubspotjobs:8346345 | Senior Accounts Payable Coordinator | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8346345 -> 404; memory said live |
| greenhouse:hubspotjobs:8351667 | Senior Sales Strategy Analyst | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8351667 -> 404; memory said live |
| greenhouse:hubspotjobs:8355054 | Sales Manager, Small Business - DACH | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8355054 -> 404; memory said live |
| greenhouse:hubspotjobs:8356758 | Head of Performance Partnerships | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8356758 -> 404; memory said live |
| greenhouse:hubspotjobs:8358993 | Lead PDM UKI, Core | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8358993 -> 404; memory said live |
| greenhouse:hubspotjobs:8378009 | Partner Specialist (Spanish and English fluency r… | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8378009 -> 404; memory said live |
| greenhouse:hubspotjobs:8382758 | Partner Specialist, Growth – EMEA (Italy & MEA) | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8382758 -> 404; memory said live |
| greenhouse:hubspotjobs:8385611 | Senior Solution Architect | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8385611 -> 404; memory said live |
| greenhouse:hubspotjobs:8386067 | Senior Manager, Revenue Accounting - Operations | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8386067 -> 404; memory said live |
| greenhouse:hubspotjobs:8386069 | Senior Manager, Technical Revenue Accounting | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8386069 -> 404; memory said live |
| greenhouse:hubspotjobs:8395247 | Partner Specialist, DACH | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8395247 -> 404; memory said live |
| greenhouse:hubspotjobs:8395598 | Lead PDM UKI, Core | remembered_live | live | HTTP 404 for this posting id | GET https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/8395598 -> 404; memory said live |

## Relevant postings (0)

None passed all six filter checks.

## Work authorization: needs a human read (3)

FILTER.md check 5 found no exclusion phrase, but the text talks about sponsorship, visas, authorization or citizenship. The agent does not decide these.

| Posting | Title | Sentence |
|---|---|---|
| greenhouse:atlassp:5315225007 | Associate, Financial Reporting | The firm and its affiliates do not discriminate in employment because of race, color, religion, gender, national origin, veteran status, disability, age, citizenship, marital or domestic/civil partne… |
| greenhouse:atlassp:5303444007 | Summer 2028 ASPire Origination Internship | Research prospective clients, sponsors, asset classes and market developments to help the team identify and understand potential financing and advisory opportunities. |
| greenhouse:hubspotjobs:5990166 | Account Executive - Mid-Market (Remote) | Navigate complex, multi-stakeholder deals by coordinating across BDRs, Pre-Sales, executive sponsors, and product specialists |

## Memory

Read version 2; final version 4. Every write attempt this run, from `state/writes.log`:

| At | Writer | Attempt | Built from (expected) | On disk (found) | Result | Version after |
|---|---|---|---:|---:|---|---:|
| 2026-12-04T05:34:14Z | run 20261204T053325Z watcher B | save | 2 | 2 | accepted | 3 |
| 2026-12-04T05:34:14Z | run 20261204T053325Z watcher A | save | 2 | 3 | rejected | 3 |
| 2026-12-04T05:34:14Z | run 20261204T053325Z watcher A | save | 3 | 3 | accepted | 4 |

Saves: `{"B": {"version": 3, "merged": false}, "A": {"version": 4, "merged": true}}`

## Diff

See `diff.md`. This compares two saved versions of the agent's memory of job postings. It shows which postings appeared, disappeared from memory, or changed status between them. 11 added, 0 removed, 87 changed status, 87 that memory listed as live are now gone by their own check.

## Control probes (deliberate break)

Posting ids that do not exist, sent to the real board APIs. The liveness rule must call them gone.

| URL | HTTP | Result | Outcome |
|---|---:|---|---|
| https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/1 | 404 | gone | as expected |
| https://api.lever.co/v0/postings/analyticpartners/00000000-0000-0000-0000-000000000000 | 404 | gone | as expected |

## Handoffs (edges)

| Edge | Condition | Result | Detail |
|---|---|---|---|
| 1->2 | memory parses and has an integer version N | pass | version 2, 163 remembered postings |
| 2->3 | each board has a posting list (every posting with id, title, URL; ids unique) or a not-collected / not-confirmed marker | pass | {"atlassp": "collected (2 postings, total 2)", "hubspotjobs": "collected (64 postings, total 64)", "analyticpartners": "collected (21 postings, total None)"} |
| 3->4 | set of (board, id) in == set out, no duplicates, every verdict in {relevant, rejected, cannot_tell} with its failed checks | pass | in 87, out 87, unique out 87 |
| 4->5 | every claim has a check result (pass / fail / cannot_tell) with a reason and a quote or HTTP status; the summary's numbers equal a recount of the trace file | pass | 435 claims, 435 checked, 0 malformed; summary recount: all equal |
| 5->6 | every accepted write had expected == found; final version == N + accepted writes; every remembered fact has board, URL and fetch time | pass | N=2, accepted writes 2, final version 4, records missing provenance: 0 |
| 6->done | report numbers equal a recount of trace.jsonl; every dropped claim and failed check appears under Flagged | pass | report counts equal the trace recount; all failed checks listed |

## Not checked by this run

- Whether a filter-rejected posting is in fact wrong for the persona (that is the label sheet's job, JS3).
- Pay outside USD, and pay stated only as text without a $ sign.
- Anything the posting says only in an image or attachment.
- Sponsorship: the check-5 phrase list both makes and (for exclusions) checks the claim; only the wider word scan is a different rule.
