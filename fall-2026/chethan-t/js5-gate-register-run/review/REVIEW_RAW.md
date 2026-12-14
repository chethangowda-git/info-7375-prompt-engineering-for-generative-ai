I found 17 problems. The most serious: the one approval Chethan actually gave (the recovery shortlist) cleared two postings the filter had rejected, and the gate acted on them anyway. One of the two is a posting the packet's own evaluation set lists as one the agent must skip.

**How I checked:** I read all ten packet documents, LINKS.md, ASSIGNMENT.md, every file in `gate/`, the approval and decision records, the run outputs, the evaluation, the controlled-failure files, CLAIMS.md, FILTER_NOTES, FRICTIONAL, JS5_PROMPT, RUN_LOG, and the JS1–JS4 files the packet links to. Several things were outside my folder, so I couldn't check them: git history (commit order and timestamps), `tests/`, `agent/`, `gate/report.py`, `evidence/check_*.py`, `state/proposals/`, and the `results.json` files. Wherever a finding depends on those, I say so.

Paths below are relative to `repo/fall-2026/chethan-t/js5-gate-register-run/`.

---

### High

**1. Chethan's one real approval cleared two filter-rejected postings, and the gate acted on them.**
- **Where:** `state/decisions/SYNTHETIC-recovery-20261212T093632Z.jsonl` (both postings re-checked with `"verdict": "rejected"`, then `"decision": "act"`); `controlled-failure/RESULT.md:29-30`; `gate/demos.py:194-197`; `gate/core.py:176-196`; `packet/05-gates.md:7,16`; CLAIMS D2; FRICTIONAL entry 1.
- **What the files show:**
  - The two postings are 006928a3, "Data Science Co-Op", and 04ae2786, "Senior Manager of Sales Development".
  - 006928a3 is evaluation item 3, the "Authorization mismatch" the agent must skip: `EVALUATION.md:28`, `APPROVAL.md:26`.
  - They got onto the list because the demo picks "the first 2 live postings" by sort order and never looks at the verdict.
  - `decide()` only asks whether the verdict *changed* since the proposal. It never requires `relevant`.
  - The approval came 12 seconds after the refusal (10:31:57Z, then 10:32:09Z).
  - The packet calls this the "reviewed recovery" and one of "two real human decisions", and never mentions what was on the list.
- **How I checked:** I compared the decision record with EVALUATION item 3 and read the selection code and `decide()`.
- **Verified.** That the approval was a rubber stamp is my judgment.

**2. The evaluation set can't show a missed good job, and the agent has never proposed a posting a human accepted.**
- **Where:**
  - All 7 items are must-skip: `APPROVAL.md §5`, `gate/evaluate.py:47-63`.
  - JS3 kept 0 of 163 and rejected the one posting Chethan labelled relevant, 8208410 (`js3.../SIGNOFF.md:40`).
  - JS4 found 0 relevant on both days (`js4.../README.md:10`).
  - JS5 kept 1 of 77, and Chethan refused it.
  - The JS1 contract calls a missed opportunity "the worse error" (`CONTRACT.md:120-123`).
- **What follows:** a filter that rejects everything also scores 7/7. Three of the five real items (1, 4, 5) were skipped only because the posting was gone (404). So the live filter was tested on just two real postings; items 4 and 5 were judged on saved Nov 27 / Dec 4 text.
- **How I checked:** I read EVALUATION.md and the earlier sign-offs.
- **Verified.**

**3. The decision and the audit note are missing, and the sign-off has not been given (stated once).**
- **Where:** `packet/09-audit-note.md` and `packet/10-transfer-reflection.md` are all TODOs; `05-gates.md:32` says "JS5 sign-off: not given".
- **What's missing:**
  - No Gap Account, no reviewer findings and no verdicts on them.
  - No ship/narrow/defer/stop decision and no transfer reflection.
  - No sign-off with "Not checked" entries.
  - The packet doesn't link a JS5 README.md, SOURCES.md or SIGNOFF.md. I couldn't confirm they exist.
- **What it costs:** roughly 6 + 6 points plus part of the 12, under ASSIGNMENT.md:58.
- **Verified.**

### Medium

**4. The controlled failure took no risk, and its "reviewed recovery" is the problem in Finding 1.**
- **Where:** `06-premortem.md:14-16`; `EVALUATION.md:17,26`; `APPROVAL.md:24`; `js4.../SIGNOFF.md:42-45`; CLAIMS F2.
- **What the files show:**
  - 5831802 had been known gone since Dec 4 and was confirmed by hand on Dec 6.
  - The evaluation's own re-check already got a 404 for it at 09:36:13Z, before the prediction commit at 09:37:52Z (going by CLAIMS F2; I couldn't see git).
  - 06 admits the outcome was a sure thing but doesn't mention that the 404 had already been seen.
  - The "independent check" is the same JS4 per-ID API lookup the run and the evaluation already use. JS4's own sign-off (lines 89-93) says checks against the same vendor aren't independent.
- **How I checked:** I compared timestamps.
- **The timeline is verified from records; the independence point is my judgment.**

**5. "Only Chethan can approve" isn't enforced, and typing the fingerprint doesn't show he reviewed anything.**
- **Where:** `gate/core.py:155` (string compare on the name); `gate/approve.py:25-26`; `runs/.../proposal.md:41-47`; CLAIMS D3; FRICTIONAL entry 1.
- **What the files show:**
  - Anyone, or Claude Code, can type "Chethan".
  - Chethan typed his decisions into the Claude Code chat, and Claude Code ran them.
  - The proposal pre-fills the approve command with the fingerprint, so "nothing written unless the typed fingerprint matches" (`03:16`) just checks that something was copied correctly.
- **Code verified.** The review-quality point is my judgment.

**6. The simulated-approval guard can be bypassed by relabelling a proposal.**
- **Where:** `gate/core.py:22` (FP_FIELDS leaves out `label`) and `:157`; `gate/approve.py:33-37`.
- **What happens:** change a real proposal's `"label"` to `"SYNTHETIC"`. The fingerprint doesn't change, so the "file changed" check passes. After that, an approval marked `simulated: true` counts.
- **Why it matters:** `05-gates.md:7` says "the gate never lets a simulated approval count on a real shortlist". That depends on an unprotected field, and the `simulated` flag is self-declared anyway.
- **How I checked:** I traced the code; I didn't run it.

**7. The attention budget lets the model score decide what Chethan sees.**
- **Where:** `APPROVAL.md:34`; `gate/core.py:105-111`; `03:14` ("the answer ranks, never decides"); `js3.../SIGNOFF.md:66`.
- **What the files show:**
  - When more than 10 postings qualify, the fit score alone decides which 10 are shown and which are deferred.
  - JS3 showed the score disagreed with Chethan (8208410 scored 0.12–0.30 although he labelled it relevant).
  - There is no minimum score: a posting with fit 0.1 was shortlisted.
  - This path has never run, since the queue was 1.
- **Code verified.** The risk is my judgment.

**8. "Not yet" and "someone else" never ran on real or evaluation data.**
- **Where:** `05-gates.md:24-26`; EVALUATION.md (no item lands in deferred or escalate); `report.md:9` (0 deferred, 0 to the international student office).
- **What the files show:**
  - The only evidence is `tests/test_gate_core.py`, which isn't linked and wasn't in my folder.
  - The REGISTER's deferral case was never triggered.
  - The assignment says the gate must be *able to* do this, and here that rests on unseen tests.
- **Verified that it's absent** from the runs I could see.

**9. The register leaves out the data sent to Claude, and 03 says the only network call is the board GET.**
- **Where:** `03-action-surface-map.md:21`; `REGISTER.md:16-19` ("Fetch outside the allow-list (the board APIs only)"); `gate/evaluate.py:172-182`; `report.md:21` (claude 1/50).
- **What the files show:** `claude -p` sends posting text to Anthropic. That isn't a board API, and the Data table doesn't list it as a place data goes.
- **Verified.**

**10. Unredacted data stays in the repo, and deleting folders doesn't remove it.**
- **Where:**
  - JS4's raw responses are still unredacted: `02:30`, `gate/evaluate.py:43`.
  - The JS5 run removed 4 emails from Analytic Partners: `gate.json`.
  - The claim that JS4's saved files from the same board contain none rests on a scan whose output wasn't saved (`02:30`).
  - REGISTER says deletion is "deleting the folders and committing" (`REGISTER.md:6`), but git history keeps the files.
  - REGISTER lists storage as `runs/` and `state/` and leaves out `jobs/raw/`, which 02 lists.
- **Documents verified.** That JS4 files probably contain the same emails is my judgment, which I couldn't check.

**11. The redaction hook covers only the board-list responses.**
- **Where:** `gate/run.py:33-44` (only `fetch_watcher` is overridden); `02:24` says redaction "runs on every board response".
- **What the files show:** the run's 77 per-posting liveness GETs go through JS4's unchanged code. I couldn't see whether JS4 saves those response bodies.
- **Partly verified.**

**12. Several things a real user of this agent needs are never checked.**
- **Where:** `FILTER.md:5,17`; `RULE_CHANGES.md:81-82` ("participates in the E-Verify program in certain locations… No filter rule reads it"); `core.py:30-31` (escalates only if a posting says it *doesn't* use E-Verify); CLAIMS (the removed orphan claim).
- **What the files show:**
  - E-Verify, which STEM OPT requires, is never confirmed.
  - The one proposed posting looks like a labour-certification ad (Master's required, "2 years in the position offered"). The agent can't detect that.
  - The "Sr." title gap (FILTER_NOTES) lets senior roles skip the years check.
  - There are only 3 boards; ATLAS SP had 4 postings.
- **Files verified.** The risk assessment is my judgment.

**13. The packet edits and cites a file students must not edit.**
- **Where:** `logs/RUN_LOG.md:3-5` ("Students: do NOT edit this file… CI rejects PRs that modify this file"), then student entries at lines 81-114; `07-evidence.md:23` cites it as evidence.
- **Other points:**
  - Line 96 states "5 deliberate mutations each caught" as fact, although CLAIMS B4 marks that UNSUPPORTED.
  - Lines 82 and 94 say the JS4 and JS5 branches were "not pushed". That's a risk for the GitHub-posting points.
- **Verified.**

### Low

**14. The gate's final re-check looks only at title, URL and verdict.**
- **Where:** `gate/core.py:182`; `gate/check.py:92-95`.
- **What's missing:** the international-student-office escalation patterns and JS4's location and work-authorization checks are not run again before the gate acts. A posting that adds "will require sponsorship now or in the future" without changing check 5's verdict would still go through.
- **Code verified.**

**15. The cited JS3 sign-off is dated before what it describes.**
- **Where:** `js3.../SIGNOFF.md:47` is signed "nov 25 2026", but lines 12 and 30 describe events of 2026-11-26. `JS5_PROMPT.md:6` mentions "the JS3 SIGNOFF.md edit" as uncommitted during JS5. `05-gates.md:31` presents it as signed.
- **Dates verified.** That the signature may have been added late is my judgment.

**16. The link check is shallow.**
- **Where:** `LINKS.md:57-59` checks the same three phrases for the §1, §4 and §5 anchors in JS4 PLAN.md, so §1 and §4 content isn't verified. Line 67 passes the recovery-approval link on the strength of `"simulated": false`, although that record actually undercuts the claim it backs (Finding 1). The JS1 GitHub link was checked only against the local copy (line 9).
- **Verified.**

**17. The REGISTER's "people" and "contest" sections are thin.**
- **Where:** `REGISTER.md:27` offers a GitHub issue as the way to contest, but the branches weren't pushed (RUN_LOG). The contest route covers employers but not recruiters whose names the redaction can miss (`redact.py:9`). The labels don't cite any "real policy", which ASSIGNMENT.md:21 asks for.
- **Verified.**

---

**Checked and consistent:**
- Claim counts in CLAIMS.md: 26 total, 21 supported, 3 qualified, 2 unsupported.
- Counts and fingerprints across the run, gate.json, the proposal and RUN_LOG.
- The changed-posting demo.
- The fingerprint construction.
- The packet's descriptions of the JS1–JS4 documents.

The packet is also open about several of its own gaps: the "Sr." title gap, the trick posting that passed 5 of 6 checks, the write-policy mismatch, and the unsupported claims B4 and B5.
