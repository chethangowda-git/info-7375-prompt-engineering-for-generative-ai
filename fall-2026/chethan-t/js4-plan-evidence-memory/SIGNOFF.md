# SIGNOFF: Job-Search Agent 4

## Executive summary

This is my sign-off for the agent. It records what was checked and how, what was not checked, what the agent does not show, and who did which part of the work. Read it before trusting any result in this folder.

Main points:
- The memory rules, the liveness rules, the planted-error check and the injection handling are covered by tests and by two real runs.
- **Claude wrote all the tests and all the code. I made the plan, the review verdicts, and the choice of counterexample.** So the tests and the code share an author, and that limits what the tests prove.
- I read the draft, added what I checked by hand, and signed it on Dec 6, 2026.

## Sign-off

```text
Sign-off — Job-Search Agent 4
Checked:      Stale writes are rejected and nothing is lost: test_stale_write_is_rejected_and_logged,
              test_both_read_N_second_write_rejected_then_merged_once, test_second_conflict_after_merge_is_refused,
              test_prediction_holds_without_the_version_rule; on real runs, state/writes.log shows the
              rejection on Day 1 (triggered on purpose) and on Day 2 (not triggered).
              An empty board is "not confirmed", never "gone": test_empty_board_is_not_confirmed_never_collected_as_empty,
              test_remembered_posting_on_empty_board_keeps_its_status_until_its_own_check.
              Gone means this posting's own lookup said 404/410; anything else is "cannot tell": test_404_and_410_are_gone,
              test_redirects_and_server_errors_are_cannot_tell, test_200_whose_text_says_closed_is_cannot_tell;
              2 fake control ids returned 404 on both real runs.
              Planted error caught (99 in the claim, 42 in the trace): test_planted_99_in_claim_42_in_trace_is_caught,
              evidence/planted/.
              Posting text is data, never instructions: test_injection_in_title_does_not_make_a_posting_relevant,
              test_injection_does_not_change_other_postings, test_injection_text_is_stored_verbatim_as_a_string,
              evidence/injection/ (0 of 163 verdicts changed).
              Every remembered fact has board, URL and fetch time: test_every_fact_has_board_url_and_fetch_time
              and edge 5->6 on both real runs.
              Non-USD pay is never passed as a US salary: test_pay_currency_is_read_from_the_sentence_and_non_usd_is_cannot_tell.
              The network budget refuses before a request: test_network_budget_refuses_before_the_request.
How:          Claude wrote every test and all the code. The tests were committed before the agent code
              (e798449, then af6b537), but Claude wrote both, so no test was written by me before I read
              Claude's code. I made the plan (v1), every review verdict, and the choice of
              counterexample B; I set the budgets and the boards.
              By recomputation, with Claude's help: the Day 2 diff was recounted from the saved files
              (Day 1 - gone + added = Day 2 for each board; all 87 gone had HTTP 404 and none was on
              the list) by a script Claude ran on Dec 4.
              Mutation check, by Claude: removing the version rule fails 4 tests.
              By hand (Dec 6, browser): opened the job pages of 3 postings marked gone on
              Dec 4 (HubSpot 5831802, Analytic Partners 9524884a, HubSpot 7666937) and 1 marked live
              (HubSpot 5986119). All 4 showed the job as gone. The 3 gone ones confirm the agent's
              404s from a different source. The live one closed after the Dec 4 run, so "live" was
              true then but not now. 3 of 87 is a small sample.
Not checked:  1. The tests and the code have the same author (Claude). A shared misunderstanding of
                 PLAN.md would pass its own tests. No test was written by me.
              2. 'Gone' was checked against a source outside the board's API only for 3 of 87
                 postings (by hand in a browser, Dec 6; see How). For the other 84, the per-id 404 and
                 the absence from the list both come from Greenhouse (or Lever), so a change on the
                 vendor's side would fool both.
              3. Only the version rule was mutation-tested. The pay, liveness and quote checks were not.
              4. The model step (claude -p, JS3 scorer) never ran on a real posting: 0 postings were
                 relevant on both days. Its only use was 2 calls in the injection demo.
              5. Budget growth, found on Day 2, not fixed. Every remembered posting missing from the
                 list is re-checked every run, including ones already confirmed gone, and memory
                 never drops one: Day 2 used 179 of 200, and a run with no change would use 179 again.
                 What a real run reports when the budget runs out during liveness checks was not
                 tested. Future work: stop re-checking postings already confirmed gone by their own
                 404/410 (the same run would cost 92), accepting that a mistaken 404 stays "gone".
              6. The all-"cannot tell" gap, found on Day 2, not fixed. Edge 4->5 does not block a run
                 in which every claim is "cannot tell" (review #18, only half built); the report shows
                 the counts but nothing stops the run.
              7. Any OS other than macOS (memory needs fcntl).
Not claiming: That any posting fits me: 0 were relevant on either day.
              That "gone" means the job was filled or cancelled; only that the board's API returns 404 for it.
              That the Day 2 diff is a one-day result: it covers 7 days.
              That the two watchers are two opinions: they are independent only in what they fetch
              (different platforms); they share one process, budget, memory, machine and filter.
              That the fit score in the injection demo (0.55) is a check: it is a model judgment.
              That this works for any board, company or ATS other than the three watched.
Signed or withheld: Signed: Chethan Gowda GT, Dec 6 2026
```

## Driver's seat

| Task | Claude should | I should | Why |
|---|---|---|---|
| The plan | Review it harshly, in a fresh session that has not seen my reasoning | Write it, before any run, and decide what changes | The plan states what I will rely on; a reviewer can find holes, but cannot decide what matters to my search |
| Review criticisms | Check each against the code and data and say if it is true | Give the verdict: accept, reject, or leave open | Several criticisms were false for this code (C, E, #12's negation claim); a verdict is a judgment about my risk, not a fact |
| The counterexample | Find candidates (it found A–E) | Choose the one that changes the plan (B) | Which failure is worth changing the plan for depends on what I would act on |
| Tests and code | Write them, tests first, from the plan | Read them and run them; decide if they test what the plan says | Execution is cheap; whether a test checks the right thing is the human part |
| Running | Run the agent within the budgets; save everything | Set the budgets and the boards; decide when to run | The budget is a limit on my resources, set by me |
| Reporting | Count, recount, cross-check, and flag anything implausible (87 gone) | Decide whether a surprising result is believable | A machine can check that numbers agree; whether they are plausible needs knowledge of the market |
| **Which check counts as independent** | List each check's source and how it could fail | **Decide it** | See below |
| Sign-off | Draft it, with the honest "not checked" list | Read, correct, and sign or withhold | The signature is my claim, and I answer for it |

**Why deciding which check counts as independent stays mine.** A check is independent only if it fails differently from the thing it checks. Whether two checks fail differently is a claim about where their information comes from, and the agent cannot verify that about itself.

Claude wrote both the claims and the checks. If it also decided which checks count as independent, the same author would be grading its own work, the thing this assignment is meant to prevent.

This run shows how easy the mistake is. On Day 2 the "gone" result is backed by two signals that agree: the posting's own 404, and its absence from the list. They look like two checks, but both come from the same vendor's API, so one change on Greenhouse's side would fool both. My Dec 6 browser check was the independent source for 3 of them. Only someone who decides what counts as a different source, and is accountable for the result, can say "these two agree, but they are not independent". That is me.
