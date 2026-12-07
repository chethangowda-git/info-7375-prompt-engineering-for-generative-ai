# Rule changes after measuring

## Executive summary

This page records every change to the job filter's rules that was decided after
the filter had been run on real postings, and every change that was considered and
turned down. For each one it gives the decision, who made it, the reason, and what
the data actually showed.

Read it to see why the filter's rules are what they are, and how much each change
mattered. Four decisions were made. One phrase was removed from the list that
counts as evidence of visa sponsorship, because it also matches "not able to
sponsor". One extra text field was added to one job board's descriptions. One
proposed widening of the job-title rule was rejected, because it would let
sales-engineer roles through the title check. And two phrases were added to the
work-authorization check after a real posting said "not eligible for visa
sponsorship" and the filter missed it.

On the 163 postings collected on 26 November 2026, no change altered a verdict:
the same 0 postings were kept and the same 163 rejected. The last change did
correct the record for one posting, which now shows that it excludes sponsorship.

## Record

- Filter version: FILTER.md v1.1 -> v1.2 (commit `01393c9`)
- Code: `filter.py` updated in `8a828c0`; tests in `f241e8c` (66 pass)
- Data: the 2026-11-26T03:43:43Z collection, 163 postings (ATLAS SP 0, HubSpot 141, Analytic Partners 22)
- Re-run: `601f697`. Compared posting by posting with the v1.1 run (`2307ae0`):
  0 differences in verdict, failed checks, or matched words. The audit and label
  sheets are unchanged.
- Decisions: Chethan. Measurements: Claude (read-only scripts over `jobs/raw/` and `results.json`).

| Change | Status | Decided by |
|---|---|---|
| "able to sponsor" as a support phrase for "sponsors visas" | **CUT** | Chethan |
| Lever `additionalPlain` in the description | **ADDED** | Chethan |
| "engineer" alone as a role word (check 1) | **REJECTED** | Chethan |
| "not eligible for visa sponsorship", "not eligible for sponsorship" in check 5 (v1.3) | **ADDED** | Chethan |
| Cut "Python" from the topic words (check 6) | **REJECTED**: kept as a known false friend | Chethan |
| "REST" in check 6 → "REST API", "REST APIs", "RESTful" (case-sensitive) (v1.4) | **CHANGED**: bare "REST" CUT | Chethan |

The years-of-experience parsing (check 3) and the "Remote with no country" rule
(check 4) were Claude's interpretations in v1.1. Chethan approved them unchanged
and v1.2 writes them into FILTER.md. That is a change of status, not of behavior.

## CUT: "able to sponsor" from the "sponsors visas" support phrases

**Reason (Chethan):** "able to sponsor" matches inside "not able to sponsor". It is a false friend.

**Evidence:**

- Under whole-word matching, "able to sponsor" does match inside "We are not able
  to sponsor visas": "not" is a separate word, so nothing blocks the match. (Inside
  "unable to sponsor" it does not match, because "un" is joined to "able".)
- In the v1.1 code a contradiction was already checked before support, so "not able
  to sponsor" was labeled *contradicted*, not *supported*. The phrase was a latent
  risk: any version that checked support first would have read a refusal as support.
  The wrong version `label_claim_support_first` in `tests/wrong_versions.py` shows this.
  `test_support_first_with_able_to_sponsor_version_is_caught` catches it.
- 0 of 163 postings contain "able to sponsor" anywhere, so the cut changed no result here.
- Side effect: a sentence like "We are able to sponsor visas" is now *insufficient* ("I cannot tell"), not *supported*.

## ADDED: Lever `additionalPlain` to the Analytic Partners description

**Reason (Chethan):** Lever postings often put sponsorship statements in
`additionalPlain`, so check 5 could miss them.

**Evidence:**

- All 22 Analytic Partners postings have `additionalPlain` (11 distinct texts). It
  holds company-culture and diversity statements.
- On this sample, none of the 22 contains a check-5 phrase, a topic word that is not
  already in the rest of the description, or any wording about sponsorship,
  citizenship, clearance, visas, or work authorization. **This sample does not show
  the reason; the change is kept as a precaution.**
- The one Analytic Partners sponsorship statement in this sample, "This position is
  not eligible for visa sponsorship" (posting `006928a3…`, Data Science Co-Op), is in
  the main description, not `additionalPlain`. Check 5 did not catch it under v1.2
  either: none of its eight phrases matched that wording. Closed in v1.3 (below).
- One `additionalPlain` sentence is relevant to the persona and is now part of the
  description: "Additionally, Analytic Partners participates in the E-Verify program
  in certain locations, as required by law." No filter rule reads it.
- Test: `test_check5_phrase_in_lever_additionalplain_is_caught`. It catches the v1.1
  mapping (`normalize_lever_without_additional`).

## REJECTED: "engineer" alone as a role word

**Reason (Chethan):** it would let the 10 Solutions/PreSales Engineer sales roles on
HubSpot pass the title check.

**Evidence:** with "engineer" added to check 1, these 10 HubSpot titles would pass
check 1:

| Posting | Title | Location |
|---|---|---|
| 8223099 | Lead PreSales Engineer - German Speaking | Flex - Berlin, Germany |
| 6887348 | Lead PreSales Engineer - German Speaking | Remote - Germany |
| 7666937 | Lead PreSales Solutions Engineer - Benelux and Nordics | Dublin, Ireland |
| 8222830 | Lead Solutions Engineer - German Speaking | Flex - Berlin, Germany |
| 7873690 | Lead Solutions Engineer \| Upmarket, ANZ | Sydney, Australia |
| 8401399 | Lead Solutions Engineer \| Upmarket, ANZ | Remote - Australia |
| 7953436 | Senior Solutions Engineer (IC), Tokyo-Japan (P) | Tokyo, Japan |
| 8223123 | Senior Solutions Engineer - Polish speaking | Remote - Ireland |
| 8066767 | Senior Solutions Engineer - Polish speaking | Remote - Spain |
| 7741758 | Senior Solutions Engineer - Polish speaking | Flex - Dublin, Ireland |

- Each of the 10 would still fail checks 3, 4 and 6, so on this sample none would be
  kept. The rejection keeps check 1 meaning what it says: the title names a
  software role.
- Two more titles would also pass check 1. Senior AI Engineer (8208410, Remote - USA)
  would then fail only check 3. Staff Analytics Engineer (7988079, Remote - USA) would
  then fail only check 2.
- "Manager, Analytics Engineering, Data & AI Foundations" would not pass: "Engineering"
  is not the whole word "engineer".

## ADDED (v1.3): "not eligible for visa sponsorship" and "not eligible for sponsorship" to check 5

**Reason (Chethan):** a real exclusion was missed. Analytic Partners posting
**`006928a3-9a6d-49a3-be4f-46d77f0bb302`** (Data Science Co-Op, Miami, Florida, United
States) says "This position is not eligible for visa sponsorship", and none of the
eight v1.2 check-5 phrases matched it.

**Record:**

- Filter: FILTER.md v1.3 (`d1647e4`). Tests first (`6d7bc82`: 3 failed on v1.2), then
  `filter.py` (`47e137a`: 70 pass). Re-run: `e985c2b`.
- Tests: both phrases are in `test_check5_each_phrase_fails`.
  `test_not_eligible_for_visa_sponsorship_fails_check5` uses the posting's exact sentence.
  `test_v12_phrase_list_version_is_caught` shows the v1.2 phrase list misses it.
- The two phrases also count against the claim "sponsors visas": a posting that says
  it is not eligible for sponsorship is labeled *contradicted*, with the sentence quoted.

**Evidence (v1.2 run compared with the v1.3 run):**

- **No verdict changed.** 0 kept, 163 rejected, 0 cannot tell, as before.
- One posting changed: `006928a3` now fails checks **1 and 5** (was: check 1 only).
  Check 5 matched "not eligible for visa sponsorship". No other posting changed.
- `006928a3` was the only posting that failed exactly one check, so the sample now
  has **no closest calls**. Under the fixed seeds, a rebuild would drop that row from
  the audit sheet (31 to 30 rows; the 30 random rejects are unchanged) and would
  replace 34 of the 40 label-sheet rows. The sheets were **not** regenerated: that is
  Chethan's decision.

**Sheet decision (Chethan):** neither sheet is regenerated.

- Label sheet: unchanged (40 rows, drawn under v1.2 with seed 7376). Labels judge
  relevance, not the filter's verdict, so the v1.2 draw remains a valid sample.
- Audit sheet: unchanged at 31 rows. The `006928a3` row was **drawn under v1.2** as
  the only closest call (`audit/sampling.json` still lists it under `closest_calls`,
  which was true for that draw). Only two of its cells were **updated to the v1.3
  values**. `failed_check` went from "1 role" to "1 role; 5 work authorization".
  `matched_words` gained "check 5: not eligible for visa sponsorship". Every other
  cell and row is byte-for-byte unchanged, and `my_verdict` / `my_note` stay blank.
  Under v1.3 this row is no longer a closest call; it stays on the sheet as the row
  the v1.3 change corrected.

## REJECTED: cutting "Python" from the topic words (kept as a known false friend)

**Decision (Chethan, 2026-11-26):** keep "Python" in check 6. Arjun uses Python
(FastAPI), and check 1 already blocks the data roles.

**Evidence:** check 6 matched "Python" in 4 postings. In 3 of them the role is data
or analytics work, not frontend or full-stack engineering:

| Posting | Title | Sentence matched | Failed checks |
|---|---|---|---|
| 006928a3 | Data Science Co-Op | "Proficient in Python and SQL." | 1 role, 5 work authorization |
| 8128853 | Manager, Analytics Engineering, Data & AI Foundations | "Experience with Python is a plus, but not required" | 1 role, 2 seniority |
| 7988079 | Staff Analytics Engineer | "Experience with Python is a plus, but not required" | 1 role, 2 seniority |

The fourth, 8208410 (Senior AI Engineer), is a software role. All three data or
analytics postings fail check 1, so the false match changed no verdict. The risk
that remains is a data role whose title happens to contain a check-1 phrase, such as
"Software Engineer, Data". There, "Python" would pass check 6 for a job Arjun may not
want. This sample has no such posting.

## CHANGED (v1.4): "REST" narrowed to "REST API" / "REST APIs" / "RESTful" (case-sensitive)

**Decision (Chethan, 2026-11-26):** in check 6, match "REST API" or "REST APIs" (whole
words, case-insensitive), or "RESTful" case-sensitive only, so the adjective "restful"
does not match. Bare "REST" is cut.

**Why it changed twice before landing:** Chethan's first wording was "REST API" or
"RESTful". Before any edit, Claude measured it against the data. "REST API" matched
**0 times**, because the only real REST mention in 163 postings is the plural "REST
APIs" (8208410), and under whole-word matching the trailing "s" blocks "REST API".
Case-insensitive "RESTful" would also match the adjective "restful". Chethan added
the plural and made "RESTful" case-sensitive.

**Record:** FILTER.md v1.4 `4ef2b80` (committed alone). Tests first `51bbc68` (6 failed
on v1.3). `filter.py` `a1816e8` (88 pass). Re-run `02b870a`. Tests:
`test_check6_rest_v14` (REST APIs, REST API, RESTful match; "week of rest" and
"restful" do not), `test_v13_bare_rest_version_is_caught`,
`test_case_insensitive_restful_version_is_caught`.

**Evidence (v1.3 run compared with the v1.4 run):**

| Word | v1.3 | v1.4 |
|---|---|---|
| bare "REST" | 14 postings, 13 of them the word "rest" ("week of rest", "rest assured") | not a topic word |
| "REST API" | — | 0 postings |
| "REST APIs" | — | 1 posting (8208410) |
| "RESTful" (case-sensitive) | — | 1 posting (8208410) |
| adjective "restful" | — | 0 postings in the data; excluded by case |

- **No verdict changed:** 0 kept, 163 rejected, 0 cannot tell.
- **13 postings now also fail check 6.** They matched only the word "rest": 5988680, 7137634, 5986173,
  5986171, 5986419, 5986418, 5986358, 5986360, 5986399, 5986990, 5986989, 5986981,
  5986980. Failed checks went from [1, 4] to [1, 4, 6].
- **8208410:** its check-6 words changed from Node.js, Python, REST to Node.js, Python, REST
  APIs, RESTful. Its distinct-topic-word count went from 3 to 4, because one concept now
  counts as two topic words. That affects ranking only, and with 0 kept nothing is ranked.
- **No score changed.** The scorer does not read check 6, and C4's gate reads only the
  verdict. `metrics.json` recomputed identically. The tool server's B0 scores are the same.
- **Downstream, kept at v1.3 by Chethan's decision (2026-11-26):**
  - `shortlist/SHORTLIST.md` stays at v1.3, with a line saying so. Under v1.4 its third
    closest reject would be 7988079 (Staff Analytics Engineer), not 5986171, which now
    fails three checks. 5986171 still shows the relevance-is-not-entailment case as v1.3 did.
  - **The audit sheet stays as drawn.** Two rows keep their v1.3 `matched_words` value
    "check 6: REST": **5986358** (Senior Account Executive, Mid Market - Hebrew speaking)
    and **5986981** (Small Business Account Executive - DACH). Under v1.4 neither matches
    check 6, so both would read failed checks "1 role; 4 location; 6 topic" with no check-6
    word. Chethan's verdicts on both (agree) were made on the v1.3 values and are unchanged.
