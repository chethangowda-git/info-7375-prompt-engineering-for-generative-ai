# Sign-off — Job-Search Agent 3

*Draft written by Claude from the session record, for Chethan to edit, then sign or withhold.*

**Checked:**

*By my own hand checks:*
- **The filter's rejects are right on a random sample.** I read 31 rejected postings (30 random, seed 7375, plus 1 closest call) and agreed with all 31 (`audit/audit_sheet.csv`, `2461157`).
- **Which postings are worth Arjun's time.** I labeled 40 rejected postings for relevance (`labels/label_sheet.csv`). I then found and corrected my own wrong label on 8112940, Dublin and Principal (`5db26d4`). 1 of 40 remains relevant: 8208410.
- **The filter rules are mine.** FILTER.md v1 through v1.4, each committed alone (`c1f457f`, `80aff12`, `01393c9`, `d1647e4`, `4ef2b80`).

*By tests, all written by Claude (88 tests, `python3 -m pytest -q`, 88 passed in Claude's runs on 2026-11-26):*
- **W1, whole-word matching:** `test_w1_real_filter_matches_whole_words_only`, `test_w1_substring_version_is_caught`
- **W2, silence is not support:** `test_w2_real_filter_says_i_cannot_tell_on_silence`, `test_w2_silence_as_support_version_is_caught`, `test_w2_keyword_alone_is_not_support`, `test_w2_supported_needs_a_quoted_sentence`
- **W3, each topic word counts once:** `test_w3_real_ranking_counts_each_topic_word_once`, `test_w3_count_repeats_version_is_caught`, `test_w3_rank_includes_only_relevant_postings`
- **Missing fields go to cannot-tell:** `test_missing_fields_go_to_cannot_tell`, `test_missing_fields_ignored_version_is_caught`, `test_remote_with_no_country_is_cannot_tell`
- **A failed board is "not collected" and the run continues:** `test_board_failure_reported_and_run_continues`, `test_failure_as_empty_board_version_is_caught`, `test_transport_error_is_not_collected`, `test_empty_board_is_collected_not_failed`, `test_latest_raw_file_is_used_and_lookalike_board_names_ignored`
- **My v1.2, v1.3 and v1.4 rule changes hold:** `test_not_able_to_sponsor_is_contradicted_never_supported`, `test_support_first_with_able_to_sponsor_version_is_caught`, `test_check5_phrase_in_lever_additionalplain_is_caught`, `test_lever_mapping_without_additional_version_is_caught`, `test_not_eligible_for_visa_sponsorship_fails_check5`, `test_v12_phrase_list_version_is_caught`, `test_check6_rest_v14`, `test_rest_v14_holds`, `test_v13_bare_rest_version_is_caught`, `test_case_insensitive_restful_version_is_caught`
- **HTML is stripped; fields map per board:** `test_html_is_stripped_before_matching`, `test_unstripped_html_version_is_caught`, `test_greenhouse_mapping`, `test_lever_mapping_uses_text_location_descriptionplain_lists_and_additional`
- **Each of the six checks:** `test_check1_role`, `test_check2_seniority`, `test_check3_experience`, `test_check4_location`, `test_check5_each_phrase_fails`, `test_check5_silent_passes`, `test_all_checks_run_and_every_failure_is_recorded`, `test_exactly_one_failed_check_is_recorded_as_one`, `test_relevant_when_all_six_pass`
- **Tool server protocol and transcript:** `test_handshake_list_and_call`, `test_unscored_posting_has_null_score_and_says_why`, `test_unknown_posting_is_a_tool_error_not_a_protocol_error`, `test_unknown_tool_is_a_protocol_error`, `test_bad_arguments_are_tool_errors_not_protocol_errors`, `test_protocol_errors`, `test_unsupported_protocol_version_gets_servers_newest`, `test_transcript_logs_every_line_both_directions_unedited`

**How:**
- **By hand:** the 31 audit verdicts and 40 relevance labels (filled in Apple Numbers), the correction of label 8112940, the FILTER.md rules and every change to them, the trust decisions on both servers, keeping "Python", keeping the inherited scorer baseline, and the decision to fix the server's bad-argument errors.
- **By a test I wrote before reading Claude's code:** none. Claude wrote every test. The tests were committed before Claude's implementation of the same feature (`69cb6f0` → `15dcc6c`, `f241e8c` → `8a828c0`, `6d7bc82` → `47e137a`, `a59932a` → `089974d`), but they are Claude's tests, not mine.
- **By recomputation:** Claude's scripts recomputed the audit error bounds (rule of three, Wilson), the scorer's confusion counts after my label correction (`451ef07`, no Claude call repeated), the posting-by-posting comparison after each FILTER.md change, and the 13 shortlist quotes against the posting text.
- **With Claude's help:** everything else. Claude wrote the collector glue, `filter.py`, the scorer glue around the inherited role scorer, the tool server, both server evaluations, the shortlist claim labels (my review pending), and these drafts. It also ran the Claude Code sessions and the fetch-server tests.

**Not checked:**
- **The repo's Claude Code hooks did not run until 2026-11-26.** `archive-guard.sh` (no-delete) and `conformance-check.sh` (Stop hook) were not executable until then (committed in `8a4fe39`). Nothing enforced them automatically during the build up to `0158a22`.
- **The collector has no retries.** One attempt per board, so a transient error marks the board "not collected". That path was tested only with fake data.
- **The audit sample is 30 random rejects.** Zero errors bound the wrong-rejection rate at about 10% (95%, rule of three), not at zero. Rare failures such as false friends and phrase gaps are mostly invisible at this size.
- **No kept posting.** 0 of 163 were kept, so how often the filter wrongly keeps a posting is untested.
- **Run-to-run noise beyond one repeat.** Only the baseline was repeated. Claude's fits vary between runs.
- **The fetch server's default configuration.** Only `--no-readability-js` and `--allowed-hosts` were tested. The Node.js/npm path, 5 MiB cap, encodings, and proxy were not.
- **The JS3 server's remaining gaps.** It answers before `initialize`, and it agrees to protocol versions it only partly implements. The "no network" claim was checked from its imports, not with a runtime trace.
- **The shortlist claim labels.** They are Claude's drafts, and I have not reviewed them yet. The shortlist also picked its 3 closest rejects under v1.3; under v1.4 the third would differ.

**Not claiming:**
- That this agent finds jobs worth Arjun's time. The filter kept 0 of 163 and rejected the one posting I labeled relevant (8208410).
- That any scorer configuration beats the baseline. C2's gain is inconclusive, within noise, on 1 relevant posting, so I kept the inherited baseline.
- That the scorer was fitted or trained on my labels. Nothing was fitted (dev has 0 relevant postings), and persistence across sessions is files being re-read, not training.
- That the JS3 server is fit for anyone else to install. I trust it for local use with Claude Code only.
- That the fetch server is safe beyond what was tested. I trust it for public pages with the allowlist on.
- That I wrote or independently verified the tests. Claude wrote them.

**Signed or withheld:** Chethan Gowda nov 25 2026 (name, date)

## Driver's seat

| Claude does | Chethan does |
|---|---|
| Fetches the boards, parses fields, strips HTML | Wrote FILTER.md and decides every change to it |
| Implements the filter exactly as written; flags rules that look wrong instead of changing them | Decides whether a flagged rule is wrong ("able to sponsor", "engineer" alone, "not eligible for visa sponsorship", "Python", "REST") |
| Writes the tests and wrong versions; runs them | Decides what the tests must prove (W1–W3 in FILTER.md) |
| Draws fixed-seed samples, builds blank sheets | Fills in every audit verdict and relevance label, and corrects his own |
| Computes error rates, intervals, confusion counts; measures each scorer change | Decides which scorer configuration to keep (the baseline) |
| Builds and tests the tool server; evaluates both servers | Makes both trust decisions |
| Drafts claim labels, reports, README, this sign-off | Reviews the drafts, adds what only he knows, signs or withholds |

**Why judging whether a posting is worth my time stays mine.** The filter can check that
a title says "software engineer", and Claude can check that a sentence says "5+ years".
Neither knows what this job search is for: which trade-offs between seniority,
location, sponsorship risk, and interest are worth an application, and what an
application costs. The data shows the gap both ways. I labeled 8208410 relevant
although the rules rejected it and Claude scored it low (fit 0.12–0.30). And I
corrected my own label on 8112940 once I checked it against Arjun's rules. Whether a
posting is useful is an experiential judgment. It is not a conformance check, so a
machine that passes every test still cannot make it for me.
