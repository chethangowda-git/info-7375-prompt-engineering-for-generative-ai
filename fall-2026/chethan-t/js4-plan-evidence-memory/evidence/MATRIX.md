# Tool evidence matrix

## Executive summary

This is the list of every claim the job-search agent makes about a posting that someone would rely on. For each claim it names the check that tests it, the mistake that check can catch, and why the check fails in a different way from whatever produced the claim. Read it to know how far to trust each column of the agent's report.

Six claim checks plus the summary-number check ran on the real Day 1 run (Nov 27, 2026, 163 postings):

- No posting check failed on real data. Every posting answered "live" through its own API call.
- The deliberate breaks worked. Two made-up posting ids came back "gone". A summary planted to say 99 postings, against a trace of 42, was caught and dropped.
- Most pay claims came back "cannot tell". That is honest: most postings state no pay.
- One claim is only partly independent: work authorization. Its exclusion check reuses the same phrase list that made the claim, and only its wider word scan is a different rule.

## Run record

- Real run: `runs/20261127T075858Z/` (Day 1, label "Day 1 (Nov 27, 2026)"). The per-check rows are in `checks.jsonl` and the per-posting API calls in `liveness.jsonl`.
- Planted error: `evidence/planted/` (see PLANTED.md). Injection: `evidence/injection/` (see INJECTION.md).
- Code: `agent/claims.py` (producers), `agent/checks.py` and `agent/liveness.py` (checks). Tests: `tests/test_claims_checks.py`, `tests/test_liveness_boards_budget.py`.

## The matrix

| Claim | Produced by | Check | Failure the check catches | Why it fails differently from the producer | Ran on Day 1? | Day 1 result (pass / fail / cannot tell) |
|---|---|---|---|---|---|---|
| **Still live** (a posting in today's list) | It appears in the board's list response | GET the posting **by id** from the board API (`boards-api.greenhouse.io/.../jobs/{id}`, `api.lever.co/v0/postings/.../{id}`). 404/410 → gone. 200 with the same id and a title → live. A 200 whose text says closed, a refused redirect, 429, 5xx or a timeout → cannot tell. | A list that still carries a closed posting. An id that no longer resolves. A posting page that says "no longer accepting applications". | A different endpoint and a separate request, made later in the run, asking the source about this one id. It does not reuse the list. Shared weakness: it is the same employer ATS, so if the ATS keeps a closed job resolvable, both agree wrongly. | Yes, 163 calls, plus 2 control ids | 163 / 0 / 0. Controls: 2 / 2 came back **gone** (HTTP 404), as expected |
| **Still live** (a posting memory remembers) | Memory: the status fact saved by an earlier run | The same by-id API call, today. Absence from today's list is never used. | **Fresh is not true**: memory says live, and the posting has closed since. An outage or empty board (counterexample B) cannot make it "gone". | Memory is a past observation. The check is a present lookup against the source. | No real data: Day 1 was the first run, with 0 remembered postings. Simulated offline in `tests/test_run_offline.py` | not applicable on Day 1 (runs from Day 2) |
| **New** | Memory lookup by (platform, board, id) in the version read at step 1 | The board's own date (Greenhouse `first_published`, Lever `createdAt`) against the last full collection of that board in memory | Memory missing a posting that already existed at the last collection: the next-day symptom of a lost update, or a missed list | The date is a field the employer's ATS sets. It is not our memory. | Yes | 0 / 0 / 163. Cannot tell: there is no earlier collection, so Day 1 is the baseline |
| **Location / remote** | FILTER.md check 4 (regex for US places) on the main location field (`location.name`, `categories.location`) | A **second structured field** with a **different, simpler rule**: Greenhouse `offices[].location` contains USA / United States / ", US"; Lever `country == "US"` | The main field is wrong or ambiguous. The two fields disagree. A check-4 regex slip, such as a state-code false match. | A different field and a different rule. Shared weakness: the same recruiter fills in both fields. | Yes | 163 / 0 / 0 |
| **Work authorization / sponsorship** | FILTER.md check 5 (exclusion phrase list) | (a) If it claims an exclusion: the quoted sentence must be an exact substring of the posting text **re-read from the raw file on disk**. (b) If it claims no exclusion: a **wider word scan** (sponsor\*, visa\*, work authoriz\*, authorized to work, citizen\*, clearance, green card, permanent resident\*). Any hit means cannot tell, and a human reads it. | (a) A quote that is not in the stored source. (b) Exclusion wording the phrase list misses, e.g. "without the need for visa sponsorship". | **Only partly.** (a) shares the producer's phrase list, so it cannot tell whether the list itself is right. (b) is a different rule (broad recall instead of narrow phrases) on the same text, not a different reader. Review #12 was accepted in part for exactly this reason. | Yes | 162 / 0 / 1. The 1 is a false hit: "executive sponsors" in a sales posting |
| **Pay** | Lever `salaryRange` if present; else a $ amount within 200 characters of "salary" / "pay" / "compensation"; else "cannot tell" | For `salaryRange`: compare with the $ amounts in the posting text (a different source). For text: the quote is an exact substring of the stored text, the currency is USD, and the amount is in a plausible salary range (annual $20k–$1M, hourly $10–$500). | A stipend or bonus near the word "pay" (counterexample D: "$1,500 learning stipend" → fail). A CAD range labelled USD. A structured field that disagrees with the text. | A different rule (value range and currency instead of word proximity), or a different source (text instead of the structured field) | Yes | 13 / 0 / 150. The 150: 140 make no pay claim, 6 Lever postings have `salaryRange` but no $ in the text, 4 are CAD |
| **Summary numbers** (postings, relevant, rejected, cannot tell, new, per board) | Running counters while postings are processed, written to `summary.json` **before** step 4 | Recount `trace.jsonl` **read back from disk** (`checks.recount`). A number that differs is dropped from the report and flagged. | A summary not derived from the trace: **planted 99 against 42**, stale counts after a merge, a copy error | A separate code path over the saved file, not the in-memory counters. It does **not** catch an error inside the trace itself. | Yes, real and planted | Real: 6 / 0 / 0 fields. **Planted: `postings` claimed 99, trace 42 → fail → dropped** |
| **Fit** (only for filter-relevant postings) | One `claude -p` call (JS3 scorer, configuration B0) | **None.** It is labelled *model judgment* and not relied on. | — | A model reading is not a check on itself. | No relevant postings on Day 1, so 0 calls | not run |

## What this matrix does not cover

- Whether a filter-rejected posting is really wrong for the persona. That needs the label sheet (JS3), not a check.
- Pay in other currencies, or pay written without a $ sign.
- Sponsorship by a different *reader*. Only a different *rule* is used.
- Liveness when the employer's ATS keeps closed jobs resolvable by id.
