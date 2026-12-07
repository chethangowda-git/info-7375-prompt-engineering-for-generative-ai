STEP 0: In fall-2026/chethan-t/js4-plan-evidence-memory/, create PLAN.md with EXACTLY
the text between the markers. Commit it ALONE: "PLAN.md v1, written before any run".
Then commit ASSIGNMENT.md, and save this whole message as JS4_PROMPT.md and commit it.

<<<PLAN.md START
# PLAN.md — Job-Search Agent 4

Version: v1 (written before any JS4 run)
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

## Change log
PLAN.md END>>>

STEP 1, the review. Do NOT build or run the agent yet.
- From a neutral folder outside the repo, run a fresh `claude -p` with PLAN.md and
  ASSIGNMENT.md. Ask it to review the plan harshly: missing steps, untestable edge
  conditions, an order that is acyclic but not runnable, gaps in the stop conditions,
  and at least one concrete counterexample that would break the plan.
- Save its raw output, unedited, as review/REVIEW_RAW.md.
- Make review/REVIEW.md: number each criticism, add your own short check of whether it
  is true for this plan, and leave a blank "Chethan's verdict" column (accept / reject +
  reason).
- Commit, then STOP. Show me the criticisms.
