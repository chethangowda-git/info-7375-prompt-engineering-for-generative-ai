# SIGNOFF: Job-Search Agent 5

## Executive summary

This is my sign-off for the agent and its approval gate. It says what was checked and how, who cleared each gate, what wasn't checked, and what I'm not claiming. Please read it before trusting any result in this folder. The full story of what went wrong along the way is in FRICTIONAL.md.

The gate's rules are covered by named tests: an approval is tied to a fingerprint, a scope and an expiry, and the gate can refuse, defer, or escalate to the DSO. The real run, the controlled failure and a replay also put those rules to work.

Claude Code wrote all the code and all the tests. I wrote the approval rules and the register, and I made every gate decision, every review verdict and the final decision. Because the same author wrote the tests and the code, the tests had a blind spot, and the review showed what that cost: the gate acted on two filter-rejected postings while all 130 tests passed.

Two real review findings are still open, and the only reviewer was a Claude session. No person reviewed this work.

Claude Code drafted this sign-off. I read it, corrected it, and signed it on Dec 14, 2026.

## Sign-off

```text
Sign-off — Job-Search Agent 5
Checked:      An approval is bound to the proposal's fingerprint, scope and expiry:
              test_fingerprint_mismatch_refuses, test_changed_posting_refuses_the_old_approval,
              test_proposal_file_edited_after_it_was_built_refuses, test_scope_mismatch_refuses,
              test_expires_24_hours_after_approval, test_expiry_is_computed_from_approved_at_not_a_stored_field,
              test_next_run_expires_the_approval, test_a_newer_run_expires_the_approval,
              test_changing_one_posting_field_changes_fingerprint, test_scope_is_in_the_fingerprint;
              the changed-posting demo (SYNTHETIC, SIMULATED): act, then refuse after one title changed.
              The agent never approves itself. Only a record typed as "Chethan" counts, and a refusal refuses:
              test_run_builds_a_real_proposal_and_never_approves_it, test_no_approval_means_not_approved_and_no_recheck,
              test_approver_must_be_chethan, test_chethans_refusal_record_refuses,
              test_refuse_is_recorded_and_check_refuses, test_approve_with_a_stale_fingerprint_writes_nothing,
              test_cli_cannot_mark_an_approval_simulated.
              Every shortlisted posting is re-checked live before the gate acts. Gone, changed or
              filter-rejected refuses, and "cannot tell" defers: test_gone_posting_refuses_before_acting,
              test_posting_changed_on_the_board_refuses, test_check_refuses_when_an_approved_posting_is_gone,
              test_filter_rejected_posting_refuses_even_if_live_and_unchanged,
              test_filter_rejected_posting_refuses_even_if_the_board_cannot_be_reached (both failed before
              the Dec 14 fix), test_recheck_cannot_tell_defers. On real boards, the controlled failure
              refused HubSpot 5831802 on its 404 (Dec 12), and the replay with the fixed gate refused both
              recovery postings as filter-rejected (Dec 14, labeled REPLAY, 2 live Lever calls).
              Deferral and the DSO: test_must_know_cannot_tell_is_deferred_not_shortlisted,
              test_filter_cannot_tell_with_no_failed_check_is_deferred, test_opt_questions_escalate_to_the_dso,
              test_register_deferral_case_escalates_even_though_the_filter_rejects_it,
              test_queue_over_10_shows_top_10_by_score_and_defers_the_rest,
              test_deferred_postings_are_never_covered_by_the_approval.
              The PAUSE file stops everything: test_paused_gate_does_nothing, test_pause_file_stops_the_run_before_anything,
              test_pause_file_stops_check_and_evaluation, test_demos_refuse_when_paused.
              Personal data is removed before saving: test_removes_personal_data, test_leaves_job_text_alone,
              test_recursive_on_board_json_and_counts, test_raw_and_trace_are_saved_without_personal_data.
              The real run removed 4 emails before saving.
              The evaluation set: 7 of 7 must-skip postings skipped, 0 fooled (evaluation/EVALUATION.md).
              132 tests pass (evidence/tests-20261214T014847Z.txt; the latest run,
              evidence/tests-20261214T032434Z.txt, also shows 132).
How:          Claude Code wrote every test and all the code. Some tests were committed before the code
              they test (87f95c9 before 55d092d; cdc5102 before 4acef2c), but Claude Code wrote both sides,
              so I never wrote a test before reading its code. test_demos.py was written before
              gate/demos.py but committed with it (9662751), so I don't count it as tests-first.
              By recomputation, with Claude Code's help: evidence/check_claims.py re-reads each record and
              recomputes every number in the report (30 claims: 26 supported, 4 narrower, 0 with no
              record). evidence/check_links.py opened every packet link and checked the words behind it.
              Mutation check, run by Claude Code on Dec 12: at first two of the five breaks didn't apply
              because of an unescaped "(" in the search pattern. After re-running with literal
              replacement, all 5 breaks each made at least one test fail. The Dec 12 output wasn't saved.
              On Dec 14 Claude Code re-ran the same 5 breaks with a stored script (evidence/mutation_check.py):
              5 of 5 caught, saved in evidence/mutations-20261214T031151Z.txt. The conformance check on the
              whole folder was also re-run and saved on Dec 14: 92 files, all conform
              (evidence/conformance-20261214T031223Z.txt).
              By my own judgment: I read the real proposal and refused it with my reason. I approved the
              recovery knowing both postings were rejected, to exercise the recovery path. I wrote 4
              predictions before the review and gave every verdict after it. The review itself was a
              fresh Claude session, and Claude Code checked each finding against the files.
              Claude Code's own drafting mistakes (a made-up commit hash, an uncounted line total,
              evidence cited to the wrong file, a broken findings table, a sentence credited to the
              wrong author) were caught before or after commit and are listed in FRICTIONAL.md
              entries 9, 10, 11, 17 and 20.
Cleared by:   Real proposal 20261212T093632Z: refused by me (Chethan), Dec 12 10:31:57 UTC, reason "Stack
                mismatch (Power BI, C#, .NET), team-lead role, Master's required; not a fit for Arjun".
                gate.check refused with 0 network calls, and nothing was approved.
              Recovery proposal SYNTHETIC-recovery-20261212T093632Z: approved by me, Dec 12 10:32:09 UTC.
                The gate re-checked both postings live (2/200) and acted. It should have refused, because
                both postings were filter-rejected (finding 1, fixed Dec 14). The Dec 12 approved file
                stays as the record of that act.
              Controlled-failure approval: SIMULATED, written by the demo, cleared by no person.
              Review verdicts (14 genuine, 8 and 10 genuine in part, 11 false positive): me, Dec 14 (8e14133).
              The decision, NARROW: me, Dec 14 (0337996).
              I typed all of these in the Claude Code chat, and Claude Code ran them exactly as typed.
              This sign-off: signed by me, Dec 14 2026.
Not checked:  1. Finding 2, not fixed: the evaluation set has no posting that should be kept, so a filter
                 that rejects everything would also score 7 of 7. Three of the five real items were
                 skipped only because they were gone (404), and two were judged on saved text, so the
                 live filter met only 2 real postings.
              2. Finding 6, not fixed: a real proposal relabeled SYNTHETIC lets a SIMULATED approval
                 count, because the label isn't in the fingerprint. The gate/approve.py docstring was
                 corrected on Dec 14 and the code wasn't. The name of
                 test_simulated_approval_never_counts_on_a_real_proposal still claims more than holds.
              3. The write-policy gap: JS2's write policy names only state/ and jobs/, but the gate also
                 writes runs/, evaluation/, demos/ and controlled-failure/, and nothing checks those writes.
              4. The typed name is taken on trust. The gate compares the string "Chethan" and can't know
                 who typed it. My decisions were typed in the Claude Code chat and run by Claude Code, and
                 proposal.md prints the full command with the fingerprint, so typing it only shows the
                 command was copied, not that the proposal was reviewed (finding 5).
              5. No human reviewer: the only review was a Claude session from the same model family that
                 wrote the code. No classmate or TA looked at this work.
              6. The finding-1 bug (the gate acting on rejected postings) passed all 130 tests that existed
                 at the time. Only the outside review caught it.
              7. Only the Dec 14 replay has no script: it ran as a Python snippet in the session. The
                 replay's inputs and result are in controlled-failure/REPLAY-after-fix.json and can be
                 read, but not re-run from the repo. The Dec 12 mutation and conformance runs left no
                 output; both were re-run and saved on Dec 14 (claim B4 supported; B5 holds only in a
                 narrower form, 92 files instead of 65).
              8. Deferral and DSO escalation never ran on a real or evaluation posting, only in tests
                 (finding 8). The final re-check doesn't re-run the DSO and must-know checks (finding 14).
              9. Redaction removes names only after cue words. JS4's raw files in the repository are
                 unredacted, though they hold 0 email addresses (finding 10).
              10. The filter decides the role from the title alone. Evaluation item 6 (sales posting
                  5990250 renamed "Software Engineer") passed 5 of the 6 checks, and check 3 (years)
                  doesn't fire on "Sr." titles. FILTER.md is unchanged; both gaps are in FILTER_NOTES.md.
              11. The claim check (evidence/check_claims.py) covers only the final report. It missed
                  evidence in FILTER_NOTES.md that was cited to a file that doesn't hold it; that was
                  found by hand and fixed (96f73b9).
              12. The JS4 run-log entry (Dec 4, e268129) is still in logs/RUN_LOG.md, the file students
                  must not edit. The two JS5 entries were moved out on Dec 14.
Not claiming: That any posting fits me: 0 were relevant in JS3 and JS4, and the one JS5 shortlisted was a
              poor fit that I refused.
              That 7 of 7 skipped means the filter keeps the right jobs. The set only tests skipping.
              That the fit score (0.1) is a check. It's a model judgment.
              That the controlled failure took a risk: 5831802 was listed as gone since Dec 4 in
              APPROVAL.md, and the evaluation saw its 404 (09:36:13 UTC) before PREDICTION.md was
              committed (09:37:52 UTC). The prediction sentence itself was in JS5_PROMPT.md at 09:23 UTC.
              That the review was independent of the builder.
              That "gone" means filled or cancelled. It only means the board's API returns 404 for it.
              That this works for any board other than the three watched.
Signed or withheld: Signed: Chethan Gowda GT, Dec 14 2026
```
