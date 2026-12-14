# SIGNOFF: Job-Search Agent 5

## Executive summary

This is the sign-off for the agent and its approval gate. It records what was checked and how, who cleared each gate, what was not checked, and what the agent does not show. Read it before trusting any result in this folder.

Main points:
- The gate's rules (bound to a fingerprint, a scope and an expiry; refuse, defer, or escalate to the DSO) are covered by named tests. The real run, the controlled failure and a replay also exercised them.
- **Claude wrote all the code and all the tests.** I wrote the approval rules and the register, and made every gate decision, the review verdicts and the final decision. The tests and the code share an author, and the review showed what that costs: the gate acted on two filter-rejected postings while all 130 tests passed.
- Two genuine review findings are not fixed, and the only reviewer was a Claude session, not a person.
- Claude Code drafted this; I read it, corrected it, and **signed it on Dec 14, 2026**.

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
              The agent never approves itself; only a record typed as "Chethan" counts, and a refusal refuses:
              test_run_builds_a_real_proposal_and_never_approves_it, test_no_approval_means_not_approved_and_no_recheck,
              test_approver_must_be_chethan, test_chethans_refusal_record_refuses,
              test_refuse_is_recorded_and_check_refuses, test_approve_with_a_stale_fingerprint_writes_nothing,
              test_cli_cannot_mark_an_approval_simulated.
              Every shortlisted posting is re-checked live before acting; gone, changed or filter-rejected
              refuses, "cannot tell" defers: test_gone_posting_refuses_before_acting,
              test_posting_changed_on_the_board_refuses, test_check_refuses_when_an_approved_posting_is_gone,
              test_filter_rejected_posting_refuses_even_if_live_and_unchanged,
              test_filter_rejected_posting_refuses_even_if_the_board_cannot_be_reached (both failed before
              the Dec 14 fix), test_recheck_cannot_tell_defers. On real boards: the controlled failure
              refused HubSpot 5831802 on its 404 (Dec 12); the replay with the fixed gate refused both
              recovery postings as filter-rejected (Dec 14, labeled REPLAY).
              Deferral and the DSO: test_must_know_cannot_tell_is_deferred_not_shortlisted,
              test_filter_cannot_tell_with_no_failed_check_is_deferred, test_opt_questions_escalate_to_the_dso,
              test_register_deferral_case_escalates_even_though_the_filter_rejects_it,
              test_queue_over_10_shows_top_10_by_score_and_defers_the_rest,
              test_deferred_postings_are_never_covered_by_the_approval.
              The PAUSE file stops everything: test_paused_gate_does_nothing, test_pause_file_stops_the_run_before_anything,
              test_pause_file_stops_check_and_evaluation, test_demos_refuse_when_paused.
              Personal data is removed before saving: test_removes_personal_data, test_leaves_job_text_alone,
              test_recursive_on_board_json_and_counts, test_raw_and_trace_are_saved_without_personal_data;
              the real run removed 4 emails before saving.
              The evaluation set: 7 of 7 must-skip postings skipped, 0 fooled (evaluation/EVALUATION.md).
              132 tests pass (evidence/tests-20261214T014847Z.txt).
How:          Claude wrote every test and all the code. Tests were committed before the code they test
              (87f95c9 before 55d092d; cdc5102 before 4acef2c), but Claude wrote both, so no test was
              written by me before I read Claude's code.
              By recomputation, with Claude's help: evidence/check_claims.py re-reads each record and
              recomputes every number in the report (30 claims: 25 supported, 3 narrower, 2 with no
              record); evidence/check_links.py opened every packet link and checked its backing words.
              Mutation check, by Claude: 5 deliberate breaks of the gate each failed a test (Dec 12);
              the output was not saved.
              By my own judgment: I read the real proposal and refused it with my reason; I approved the
              recovery knowing both postings were rejected, to exercise the recovery path; I wrote 4
              predictions before the review and gave every verdict after it. The review itself was a
              fresh Claude session; Claude Code checked each finding against the files.
Cleared by:   Real proposal 20261212T093632Z: refused by me (Chethan), Dec 12 10:31:57 UTC, reason "Stack
                mismatch (Power BI, C#, .NET), team-lead role, Master's required; not a fit for Arjun";
                gate.check refused, nothing approved.
              Recovery proposal SYNTHETIC-recovery-20261212T093632Z: approved by me, Dec 12 10:32:09 UTC;
                the gate acted. It should have refused: both postings were filter-rejected (finding 1,
                fixed Dec 14). The Dec 12 approved file stays as the record of that act.
              Controlled-failure approval: SIMULATED, written by the demo, cleared by no person.
              Review verdicts (14 genuine, 8 and 10 genuine in part, 11 false positive): me, Dec 14 (8e14133).
              The decision, NARROW: me, Dec 14 (0337996).
              I typed all of these in the Claude Code chat; Claude Code ran them as typed.
              This sign-off: signed by me, Dec 14 2026.
Not checked:  1. Finding 2, not fixed: the evaluation set has no posting that should be kept, so a filter
                 that rejects everything also scores 7 of 7. The live filter met only 2 real postings.
              2. Finding 6, not fixed: a real proposal relabeled SYNTHETIC lets a SIMULATED approval
                 count, because the label is not in the fingerprint. The name of
                 test_simulated_approval_never_counts_on_a_real_proposal still says more than holds.
              3. The write-policy gap: JS2's write policy names only state/ and jobs/, but the gate also
                 writes runs/, evaluation/, demos/ and controlled-failure/, and nothing checks those writes.
              4. The typed name is taken on trust: the gate compares the string "Chethan" and cannot know
                 who typed it. My decisions were typed in the Claude Code chat and run by Claude Code, and
                 proposal.md prints the full command with the fingerprint, so typing it shows copying,
                 not review (finding 5).
              5. No human reviewer: the only review was a Claude session of the same model family that
                 wrote the code. No classmate or TA looked at this work.
              6. The finding-1 bug (the gate acting on rejected postings) passed all 130 tests that existed
                 at the time; only the outside review caught it.
              7. The 5 mutation checks and the Dec 12 conformance run on 65 files left no saved output
                 (claims B4 and B5, unsupported).
              8. Deferral and DSO escalation never ran on a real or evaluation posting, only in tests
                 (finding 8). The final re-check does not re-run the DSO and must-know checks (finding 14).
              9. Redaction removes names only after cue words; JS4's raw files in the repository are
                 unredacted, though they hold 0 email addresses (finding 10).
Not claiming: That any posting fits me: 0 were relevant in JS3 and JS4, and the one JS5 shortlisted was a
              poor fit that I refused.
              That 7 of 7 skipped means the filter keeps the right jobs; the set tests skipping only.
              That the fit score (0.1) is a check: it is a model judgment.
              That the controlled failure took a risk: 5831802 was listed as gone since Dec 4 in
              APPROVAL.md, and the evaluation saw its 404 (09:36:13 UTC) before PREDICTION.md was
              committed (09:37:52 UTC); the prediction sentence itself was in JS5_PROMPT.md at 09:23 UTC.
              That the review was independent of the builder.
              That "gone" means filled or cancelled; only that the board's API returns 404 for it.
              That this works for any board other than the three watched.
Signed or withheld: Signed: Chethan Gowda GT, Dec 14 2026
```
