# PLAN.md — Job-Search Agent 4

Version: v1.2 (see change log)
Started from: my JS3 agent (filter.py v1.4, branch js3-chethan-t) and the Reallocation Engine's liveness check and run recipes.
Reviewer: Claude, in a fresh `claude -p` session, as first reviewer. I verify each criticism myself.

## 1. Steps

| # | Step | Inputs | Outputs | Permissions |
|---|---|---|---|---|
| 1 | Load memory | state/seen.json | postings seen before, version N | read state file |
| 2 | Fetch: Watcher A (Greenhouse: HubSpot, ATLAS SP), Watcher B (Lever: Analytic Partners) | board names | posting lists, or "<board> not collected" | network read only |
| 3 | Filter and score | postings | verdict, failed checks, score per posting | local only (JS3 filter) |
| 4 | Verify | verdicts and claims | a check result per claim | network read (liveness), local |
| 5 | Save memory (once per watcher, same file) | new state | version N+1 | write state file only |
| 6 | Report | all of the above | report.md | write report only |

## 2. Dependencies

1 → 2 → 3 → 4 → 5 → 6. Watchers A and B run side by side inside step 2 and do not depend on each other.
Acyclic: yes. Executable only if steps 2 and 4 have network access and the state file exists (the first run creates it at version 0).

## 3. Evidence on the edges

- 1 → 2: the memory file parses and has a version number N.
- 2 → 3: each board has a posting list (every posting with id, title, URL) or a "not collected" marker.
- 3 → 4: postings in = postings out, and every posting has a verdict and its failed checks.
- 4 → 5: every claim has a check result (pass, fail, cannot tell) with a quote or HTTP status, and the summary's numbers equal the trace's numbers.
- 5 → 6: the saved version is N+1, saved only if the file was still at version N.

## 4. Stop conditions and refusals

- A board fails to load: report "<board> not collected" and continue with the other watcher. No blind identical retry.
- Stale write (memory changed since it was read): refuse to save, report the conflict, reload and merge once.
- A verify check fails (e.g. the summary says 99, the trace says 42): drop that claim from the report, flag it, no retry.
- Posting text that looks like instructions: stored as plain data, never acted on.

## 5. Budgets (per run)

- Network: at most 200 requests. Claude: at most 50 `claude -p` calls. Time: at most 10 minutes.
- Only I change these, by editing PLAN.md and logging the change.

## 6. Claims and their checks

| Claim | Check |
|---|---|
| Still live | re-fetch the posting URL |
| New | look up its id in memory |
| Location or remote | read the board's location field |
| Sponsorship or work authorization | phrase lookup in the posting text (FILTER.md check 5) |
| Pay | find a $ amount in the posting text, else "cannot tell" |
| Summary numbers | recount the trace (planted error: 99 in the claim, 42 in the trace) |

## 7. Memory

- Shared state: state/seen.json, with a version number. A write is accepted only if the file is still at the version that was read.
- Every remembered fact records where it came from (board, URL, fetch time).
- Two real runs: Nov 27 and Nov 28, 2026. Show the diff, and one posting memory lists as live that is gone.

## 8. Independence of the watchers

Independent in source: different companies, platforms, and network requests, so one failing doesn't affect the other. Not independent in judgment: both run the same filter code, so they are not two opinions on a posting. A bug in filter.py hits both.

## 9. Premortem

Prediction: lost update. Both watchers read version N; the second write would silently overwrite the first. The version rule must reject it. I will trigger this on purpose.

## 10. Review counterexample

(Filled in after the review. Changes are logged below, not edited into the sections above.)

Counterexample B (review #32): a board that answers "200, no jobs" would mark every remembered posting from that board gone, and every edge in v1 would still pass (an empty list has no posting missing an id; 0 in = 0 out). The report could then present one of them as the required "posting memory lists as live that is gone", which would be false. This is not hypothetical in shape: ATLAS SP already returns HTTP 200 with 0 jobs (`meta.total: 0`, Nov 26 fetch).

Fix: an empty board means "not confirmed", never "gone". A posting is gone only after its own check says so (its per-posting board API call answers 404). Absence from a list is never enough.

## Change log

### v1.1 (Nov 27, after review)

Sections 1–9 are not edited. These changes override them where they differ.

- **Saves (#1, #2, #3, #19, #20):** each watcher re-reads the version right before saving. If it changed since the watcher read it, the watcher reloads and merges once. Every saved version is kept in `state/versions/`. Every write attempt, accepted or rejected, is logged.
- **First run (#5):** the first run creates the state file at version 0.
- **Liveness (X1, #9):** each posting is checked through the board API on the already-allowed hosts (Greenhouse job by id on `boards-api.greenhouse.io`, Lever posting by id on `api.lever.co`), not by re-fetching the posting URL, which those hosts' allow-list blocks.
- **Remembered postings (#9):** every remembered posting is re-checked each run, including ones missing from today's list, so "fresh is not true" can show.
- **Step 3 (#7):** step 3 calls `claude -p` through the JS3 scorer, so it is not "local only". Its permission is: local, plus `claude -p` within the Claude budget.
- **Step 4 (#6, #8):** step 4 gets memory as an input. A summary and a trace are written before step 4 checks them.
- **Pay (#13):** Lever `salaryRange` if present; otherwise a $ amount near "salary", "pay" or "compensation"; otherwise "cannot tell".
- **Handoffs (#16, #17):** edges compare posting ids, not just counts. An empty board is "not confirmed".
- **Retries (#23, #24):** no retries at all. If both boards fail, stop and report, and do not save memory.
- **Section 8 (#28):** "one failing doesn't affect the other" was overstated. The watchers are independent only in what they fetch: different platforms, companies and requests, so a Greenhouse failure does not stop the Lever watcher and the reverse. They share one process, one request budget, one state file and one machine, so a crash, a spent budget or a broken state file affects both. Watcher A also holds both Greenhouse boards, so one Greenhouse API change takes out all of watcher A. Corrected statement: *independent in source at the platform level only; shared in process, budget, memory and machine; not independent in judgment (same filter code).*
- **Thanksgiving (#29):** if the Nov 28 diff is empty, that stays as the honest result. A separate comparison against the Nov 26 data is added, labeled SEEDED.

### v1.2 (Dec 4)

Sections 1–9 are still not edited. Only the header line changed: it read "Version: v1 (written before any JS4 run)". v1 was written before any run (commit d90eb17); the header now points here.

- **Pay currency (CAD), added Nov 27 before the Day 1 run, recorded here late.** The v1.1 pay rule says "a $ amount", so a `$` was read as US dollars. An offline end-to-end run on the Nov 26 data showed two HubSpot postings whose ranges were in CAD ("$139,300—$139,300 CAD", "CA$ 50,600") labeled USD, and the pay check passed them as plausible US salaries. Review #13 had warned about currency; v1.1 did not act on it. Rule now: the currency is read from the same sentence (CAD / CA$ / C$, AUD / A$ / AU$, SGD / S$, NZD / NZ$, USD / US$); a bare `$` with no code is "USD (assumed)"; pounds and euros are not recognized; the pay check judges plausibility for USD only, so a non-USD amount is "cannot tell", never pass. Test first, then fix: `test_pay_currency_is_read_from_the_sentence_and_non_usd_is_cannot_tell`, in commit af6b537 (`agent/claims.py`, `agent/checks.py`). Day 1: 4 HubSpot postings in CAD came back "cannot tell".
- **Built in v1.1 but not cited until now:**
  - **#3 lock:** every read-compare-write on `state/seen.json` runs under an exclusive `flock` on `state/.lock`, so two concurrent saves cannot both pass the version check (`agent/memory.py`). Tests: `test_both_read_N_second_write_rejected_then_merged_once`, `test_second_conflict_after_merge_is_refused`.
  - **#14 matrix columns:** `evidence/MATRIX.md` has the brief's columns: claim, producer, check, failure it catches, why it fails differently, whether it ran on Day 1, and the result.
  - **#15 planted error:** the planted case is made by a named step (`python3 -m agent.demos planted <run_id>`), labeled PLANTED in its files, and kept in `evidence/planted/`, never in `runs/`. "Summary numbers" means the summary fields recounted from `trace.jsonl` (six fields: postings, relevant, rejected, cannot tell, new, postings per board). Tests: `test_planted_99_in_claim_42_in_trace_is_caught`, `test_recount_counts_each_field`.
  - **#18 quotes:** a quote passes only if it is an exact substring of the posting text re-read from the raw file on disk (`agent/checks.py`, `agent/run.py`). Built only in part: edge 4→5 does **not** fail when every claim is "cannot tell". The report shows pass / fail / cannot-tell counts per claim so a reader can see it.
  - **#21 provenance:** every remembered fact carries board, URL and fetch time (`agent/records.py`). Edge 5→6 fails if any saved record is missing one. Test: `test_every_fact_has_board_url_and_fetch_time`.
  - **#26 injection:** all posting text is data, not only text that "looks like instructions". Tests: `test_injection_in_title_does_not_make_a_posting_relevant`, `test_injection_does_not_change_other_postings`, `test_injection_text_is_stored_verbatim_as_a_string`. Demo: `evidence/injection/` (PLANTED).
- **Day 2 moved from Nov 28 to Dec 4.** Work paused for a week after the Nov 27 run, and no run happened on Nov 28. The second real run is on Dec 4, so the diff covers 7 days, not 1. More postings may open or close in a week than in a day, so this diff is not a one-day result. The #29 rule still holds: an empty diff stays as the honest result, with a separate comparison against the Nov 26 data labeled SEEDED.
- **Found on Day 2, not fixed: the request budget grows with every posting ever seen.** The v1.1 rule "remembered postings are re-checked each run" (#9) is built as: every remembered posting missing from today's list is re-checked by its own id, including postings already confirmed gone, and memory never drops a posting. Day 2 cost 3 list calls + 87 listed + 87 remembered but not listed + 2 controls = 179 of 200 requests. A run with no change at all would cost 179 again, and each new posting adds one request to every later run. The budget will run out after enough turnover; when it does, the budget refuses the remaining liveness checks and they come back "cannot tell". This weakens my rejection of #25 ("166 < 200"), which was right for Day 1 only. **Not fixed.** Future work: stop re-checking postings already confirmed gone by their own check (a 404 or 410). With that rule, the same run would cost 3 + 87 + 0 + 2 = 92. The cost: a posting that answered 404 by mistake, or came back, would stay "gone" for good.
- **Found on Day 2, not fixed: edge 4→5 passes an all-"cannot tell" run.** (Found on Dec 4 while citing #18 above, by reading the code, not by the run itself.) Review #18 asked that edge 4→5 not pass when every claim is "cannot tell". Only the other half of #18 (exact quotes) was built. A run in which every check returned "cannot tell" would still save memory and report. The report shows pass / fail / cannot-tell counts per claim, so a reader can see it, but nothing stops the run. **Not fixed.**
