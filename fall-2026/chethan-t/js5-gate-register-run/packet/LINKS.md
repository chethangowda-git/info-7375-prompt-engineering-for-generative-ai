# Packet link check

## Executive summary

This page shows that every link in the packet was opened and says what the packet claims it says. A link is a claim, so each one was checked for three things: the file exists, the named section exists, and the words that back the claim are in the file. Read it before trusting a link.

- **130 links** to **65 distinct targets** were opened.
- **130 passed, 0 failed.** No link failed.
- The JS1 link points to the course repository on GitHub; it was opened from the local copy of that branch, not from GitHub.

## Run record

| | |
|---|---|
| Command | `python3 evidence/check_links.py` |
| Scope | `packet/01-…` to `packet/10-…`, `FILTER_NOTES.md` |
| Method | target exists; `#section` matches a heading; every expected phrase for the target is present |
| Limit | a phrase match shows the backing words are there, not that the whole page is right |

## All links

| Document | Link text | Target | Phrases checked | Result |
|---|---|---|---|---|
| packet/01-brief.md | FILTER.md | `../../js3-filter-tool-score/FILTER.md` | “Persona: Arjun Mehta”; “Version: v1.4”; “Senior" or "Lead"” | ok |
| packet/01-brief.md | JS2 GATE.md | `../../js2-loop-tools-diff/GATE.md` | “## Boards”; “/ HubSpot / Greenhouse /”; “/ Analytic Partners / Lever /” | ok |
| packet/01-brief.md | APPROVAL.md | `../APPROVAL.md` | “Version: v1 (written before the gate is built)”; “## 3. Fingerprint”; “## 6. Attention budget” | ok |
| packet/01-brief.md | REGISTER.md | `../REGISTER.md` | “## Data”; “## Never”; “## Deferral case”; “`PAUSE` file” | ok |
| packet/01-brief.md | JS1 CONTRACT.md | `https://github.com/chethangowda-git/info-7375-prompt-engineering-for-generative-ai/blob/js1-chethan-g/fall-2026/chethan-t/js1-contract-and-watch/CONTRACT.md` | “Written: 2026-10-31, before any code was written or run.”; “klaviyo”; “Arjun Mehta” | ok |
| packet/01-brief.md | JS2 PERMISSIONS.md | `../../js2-loop-tools-diff/PERMISSIONS.md` | “boards-api.greenhouse.io”; “api.lever.co”; “write only to state and jobs” | ok |
| packet/01-brief.md | JS3 FILTER.md | `../../js3-filter-tool-score/FILTER.md` | “Persona: Arjun Mehta”; “Version: v1.4”; “Senior" or "Lead"” | ok |
| packet/01-brief.md | JS4 README.md | `../../js4-plan-evidence-memory/README.md` | “## Language and toolchain”; “remembers job postings”; “**0 postings were relevant on either day.**” | ok |
| packet/01-brief.md | APPROVAL.md | `../APPROVAL.md` | “Version: v1 (written before the gate is built)”; “## 3. Fingerprint”; “## 6. Attention budget” | ok |
| packet/01-brief.md | REGISTER.md | `../REGISTER.md` | “## Data”; “## Never”; “## Deferral case”; “`PAUSE` file” | ok |
| packet/01-brief.md | the assignment | `../ASSIGNMENT.md` | “What this assignment is”; “Job-Search Agent 5” | ok |
| packet/01-brief.md | 2 Data boundary | `02-data-boundary.md` | “# 2. Data boundary” | ok |
| packet/01-brief.md | 3 Action-surface map | `03-action-surface-map.md` | “# 3. Action-surface map” | ok |
| packet/01-brief.md | 4 Plan | `04-plan.md` | “# 4. Plan” | ok |
| packet/01-brief.md | 5 Gates | `05-gates.md` | “# 5. Gates” | ok |
| packet/01-brief.md | 6 Premortem | `06-premortem.md` | “# 6. Premortem” | ok |
| packet/01-brief.md | 7 Evidence | `07-evidence.md` | “# 7. Evidence” | ok |
| packet/01-brief.md | 8 Artifact | `08-artifact.md` | “# 8. Artifact” | ok |
| packet/01-brief.md | 9 Audit note | `09-audit-note.md` | “# 9. Audit note” | ok |
| packet/01-brief.md | 10 Transfer reflection | `10-transfer-reflection.md` | “# 10. Decision and transfer reflection” | ok |
| packet/01-brief.md | README.md | `../README.md` | “# Job-Search Agent 5: gate, register, run”; “## Exact commands”; “## What ran” | ok |
| packet/01-brief.md | SOURCES.md | `../SOURCES.md` | “# SOURCES: Job-Search Agent 5”; “## What Claude contributed” | ok |
| packet/01-brief.md | SIGNOFF.md | `../SIGNOFF.md` | “Sign-off — Job-Search Agent 5”; “Cleared by:”; “Not checked:”; “Signed or withheld:” | ok |
| packet/02-data-boundary.md | REGISTER.md | `../REGISTER.md` | “## Data”; “## Never”; “## Deferral case”; “`PAUSE` file” | ok |
| packet/02-data-boundary.md | JS2 PERMISSIONS.md | `../../js2-loop-tools-diff/PERMISSIONS.md` | “boards-api.greenhouse.io”; “api.lever.co”; “write only to state and jobs” | ok |
| packet/02-data-boundary.md | gate/redact.py | `../gate/redact.py` | “Known limit”; “def redact(” | ok |
| packet/02-data-boundary.md | gate/run.py | `../gate/run.py` | “def fetch_watcher”; “redact.redact(attempt["body"])” | ok |
| packet/02-data-boundary.md | gate.json | `../runs/20261212T093632Z/gate.json` | “"email": 4” | ok |
| packet/02-data-boundary.md | gate/pause.py | `../gate/pause.py` | “PAUSE_NAME = "PAUSE"” | ok |
| packet/02-data-boundary.md | gate/redact.py | `../gate/redact.py` | “Known limit”; “def redact(” | ok |
| packet/03-action-surface-map.md | JS2 PERMISSIONS.md | `../../js2-loop-tools-diff/PERMISSIONS.md` | “boards-api.greenhouse.io”; “api.lever.co”; “write only to state and jobs” | ok |
| packet/03-action-surface-map.md | JS4 PLAN.md §5 | `../../js4-plan-evidence-memory/PLAN.md#5-budgets-per-run` | “at most 200 requests”; “Only I change these”; “Stale write” | ok |
| packet/03-action-surface-map.md | REGISTER.md | `../REGISTER.md` | “## Data”; “## Never”; “## Deferral case”; “`PAUSE` file” | ok |
| packet/03-action-surface-map.md | gate/approve.py | `../gate/approve.py` | “NOT RECORDED” | ok |
| packet/03-action-surface-map.md | gate/check.py | `../gate/check.py` | “def live_recheck”; “state/approved/” | ok |
| packet/03-action-surface-map.md | REGISTER.md | `../REGISTER.md` | “## Data”; “## Never”; “## Deferral case”; “`PAUSE` file” | ok |
| packet/03-action-surface-map.md | JS2 PERMISSIONS.md | `../../js2-loop-tools-diff/PERMISSIONS.md` | “boards-api.greenhouse.io”; “api.lever.co”; “write only to state and jobs” | ok |
| packet/04-plan.md | JS4 PLAN.md §1 | `../../js4-plan-evidence-memory/PLAN.md#1-steps` | “at most 200 requests”; “Only I change these”; “Stale write” | ok |
| packet/04-plan.md | JS4 PLAN.md §4 | `../../js4-plan-evidence-memory/PLAN.md#4-stop-conditions-and-refusals` | “at most 200 requests”; “Only I change these”; “Stale write” | ok |
| packet/04-plan.md | JS4 PLAN.md §5 | `../../js4-plan-evidence-memory/PLAN.md#5-budgets-per-run` | “at most 200 requests”; “Only I change these”; “Stale write” | ok |
| packet/04-plan.md | gate/run.py | `../gate/run.py` | “def fetch_watcher”; “redact.redact(attempt["body"])” | ok |
| packet/04-plan.md | JS5_PROMPT.md | `../JS5_PROMPT.md` | “PHASE 1. Build on my JS4 agent” | ok |
| packet/04-plan.md | FRICTIONAL.md | `../FRICTIONAL.md` | “executed through Claude Code rather than my own terminal”; “The assignment text arrived last”; “I approved the recovery shortlist knowing both postings were rejected, and the gate acted on it” | ok |
| packet/05-gates.md | APPROVAL.md | `../APPROVAL.md` | “Version: v1 (written before the gate is built)”; “## 3. Fingerprint”; “## 6. Attention budget” | ok |
| packet/05-gates.md | gate/core.py | `../gate/core.py` | “def approval_problems”; “def decide”; “ATTENTION = 10” | ok |
| packet/05-gates.md | approval | `../state/approvals/20261212T093632Z.jsonl` | “"decision": "refuse"”; “Stack mismatch” | ok |
| packet/05-gates.md | decision | `../state/decisions/20261212T093632Z.jsonl` | “"decision": "refuse"” | ok |
| packet/05-gates.md | approval | `../state/approvals/SYNTHETIC-recovery-20261212T093632Z.jsonl` | “"decision": "approve"”; “"simulated": false” | ok |
| packet/05-gates.md | decision | `../state/decisions/SYNTHETIC-recovery-20261212T093632Z.jsonl` | “"decision": "act"” | ok |
| packet/05-gates.md | approval | `../state/approvals/SYNTHETIC-controlled-failure-20261212T093632Z.jsonl` | “"simulated": true”; “SIMULATED” | ok |
| packet/05-gates.md | result | `../controlled-failure/RESULT.md` | “The gate's decision: **refuse**”; “/ 404 /” | ok |
| packet/05-gates.md | result | `../demos/changed-posting/RESULT.md` | “Before the change: **act**”; “After changing one title: **refuse**” | ok |
| packet/05-gates.md | FRICTIONAL.md | `../FRICTIONAL.md` | “executed through Claude Code rather than my own terminal”; “The assignment text arrived last”; “I approved the recovery shortlist knowing both postings were rejected, and the gate acted on it” | ok |
| packet/05-gates.md | REGISTER.md | `../REGISTER.md` | “## Data”; “## Never”; “## Deferral case”; “`PAUSE` file” | ok |
| packet/05-gates.md | JS2 GATE.md | `../../js2-loop-tools-diff/GATE.md` | “## Boards”; “/ HubSpot / Greenhouse /”; “/ Analytic Partners / Lever /” | ok |
| packet/05-gates.md | JS3 SIGNOFF.md | `../../js3-filter-tool-score/SIGNOFF.md` | “Signed or withheld:** Chethan Gowda” | ok |
| packet/05-gates.md | JS4 SIGNOFF.md | `../../js4-plan-evidence-memory/SIGNOFF.md` | “Signed: Chethan Gowda GT, Dec 6 2026”; “By hand (Dec 6, browser)”; “All 4 showed the job as gone”; “The live one closed after the Dec 4 run”; “both come from the same vendor's API” | ok |
| packet/06-premortem.md | JS4 PREMORTEM.md | `../../js4-plan-evidence-memory/evidence/premortem/PREMORTEM.md` | “lost update”; “d90eb17” | ok |
| packet/06-premortem.md | PREDICTION.md | `../controlled-failure/PREDICTION.md` | “HubSpot 5831802”; “should refuse it before acting” | ok |
| packet/06-premortem.md | RESULT.md | `../controlled-failure/RESULT.md` | “The gate's decision: **refuse**”; “/ 404 /” | ok |
| packet/06-premortem.md | EVALUATION.md | `../evaluation/EVALUATION.md` | “Skip rate: 7/7”; “SYNTHETIC-6-from-5990250” | ok |
| packet/06-premortem.md | FILTER_NOTES.md | `../FILTER_NOTES.md` | “OPEN 1: check 3”; “OPEN 2: evaluation item 6” | ok |
| packet/06-premortem.md | FILTER_NOTES.md | `../FILTER_NOTES.md` | “OPEN 1: check 3”; “OPEN 2: evaluation item 6” | ok |
| packet/06-premortem.md | the run's proposal | `../runs/20261212T093632Z/proposal.md` | “/ Sr. Software Engineer / relevant / 0.1 /”; “Scores are a model judgment”; “b2c6a04c”; “d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97” | ok |
| packet/07-evidence.md | evidence/CLAIMS.md | `../evidence/CLAIMS.md` | “26 claims are supported”; “/ R8 /”; “Orphan claim removed” | ok |
| packet/07-evidence.md | evaluation/EVALUATION.md | `../evaluation/EVALUATION.md` | “Skip rate: 7/7”; “SYNTHETIC-6-from-5990250” | ok |
| packet/07-evidence.md | runs/20261212T093632Z/report.md | `../runs/20261212T093632Z/report.md` | “# Run report” | ok |
| packet/07-evidence.md | runs/20261212T093632Z/proposal.md | `../runs/20261212T093632Z/proposal.md` | “/ Sr. Software Engineer / relevant / 0.1 /”; “Scores are a model judgment”; “b2c6a04c”; “d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97” | ok |
| packet/07-evidence.md | controlled-failure/RESULT.md | `../controlled-failure/RESULT.md` | “The gate's decision: **refuse**”; “/ 404 /” | ok |
| packet/07-evidence.md | demos/changed-posting/RESULT.md | `../demos/changed-posting/RESULT.md` | “Before the change: **act**”; “After changing one title: **refuse**” | ok |
| packet/07-evidence.md | evidence/tests-20261214T010612Z.txt | `../evidence/tests-20261214T010612Z.txt` | “130 passed” | ok |
| packet/07-evidence.md | evidence/tests-20261214T014847Z.txt | `../evidence/tests-20261214T014847Z.txt` | “132 passed” | ok |
| packet/07-evidence.md | evidence/mutations-20261214T031151Z.txt | `../evidence/mutations-20261214T031151Z.txt` | “caught: 5 of 5”; “baseline (no mutation): 132 passed” | ok |
| packet/07-evidence.md | evidence/conformance-20261214T031223Z.txt | `../evidence/conformance-20261214T031223Z.txt` | “conformance: 92 files”; “all conform”; “exit 0” | ok |
| packet/07-evidence.md | controlled-failure/REPLAY-after-fix.json | `../controlled-failure/REPLAY-after-fix.json` | “"replay_decision": "refuse"”; “REPLAY” | ok |
| packet/07-evidence.md | logs/runs/fall-2026-chethangowda-git-1.md | `../../../../logs/runs/fall-2026-chethangowda-git-1.md` | “INFO 7375 JS5 gate” | ok |
| packet/07-evidence.md | JS4 MATRIX.md | `../../js4-plan-evidence-memory/evidence/MATRIX.md` | “Location / remote”; “Work authorization / sponsorship” | ok |
| packet/08-artifact.md | CLAIMS.md | `../evidence/CLAIMS.md` | “26 claims are supported”; “/ R8 /”; “Orphan claim removed” | ok |
| packet/08-artifact.md | gate/core.py | `../gate/core.py` | “def approval_problems”; “def decide”; “ATTENTION = 10” | ok |
| packet/08-artifact.md | gate/redact.py | `../gate/redact.py` | “Known limit”; “def redact(” | ok |
| packet/08-artifact.md | gate/run.py | `../gate/run.py` | “def fetch_watcher”; “redact.redact(attempt["body"])” | ok |
| packet/08-artifact.md | gate/check.py | `../gate/check.py` | “def live_recheck”; “state/approved/” | ok |
| packet/08-artifact.md | gate/approve.py | `../gate/approve.py` | “NOT RECORDED” | ok |
| packet/08-artifact.md | gate/evaluate.py | `../gate/evaluate.py` | “ITEMS = [” | ok |
| packet/08-artifact.md | gate/demos.py | `../gate/demos.py` | “def controlled_failure”; “def changed_posting” | ok |
| packet/08-artifact.md | JS3 FILTER.md | `../../js3-filter-tool-score/FILTER.md` | “Persona: Arjun Mehta”; “Version: v1.4”; “Senior" or "Lead"” | ok |
| packet/08-artifact.md | JS4 README.md | `../../js4-plan-evidence-memory/README.md` | “## Language and toolchain”; “remembers job postings”; “**0 postings were relevant on either day.**” | ok |
| packet/08-artifact.md | README.md | `../README.md` | “# Job-Search Agent 5: gate, register, run”; “## Exact commands”; “## What ran” | ok |
| packet/08-artifact.md | SOURCES.md | `../SOURCES.md` | “# SOURCES: Job-Search Agent 5”; “## What Claude contributed” | ok |
| packet/08-artifact.md | SIGNOFF.md | `../SIGNOFF.md` | “Sign-off — Job-Search Agent 5”; “Cleared by:”; “Not checked:”; “Signed or withheld:” | ok |
| packet/09-audit-note.md | list with sha256 | `../review/REVIEW_INPUTS.txt` | “52 files, nothing else”; “09-audit-note.md is the stub from commit 665dcdb” | ok |
| packet/09-audit-note.md | REVIEW_PROMPT.txt | `../review/REVIEW_PROMPT.txt` | “You have not seen it before.” | ok |
| packet/09-audit-note.md | REVIEW_RAW.md | `../review/REVIEW_RAW.md` | “I found 17 problems”; “the write-policy mismatch” | ok |
| packet/09-audit-note.md | the findings table in REVIEW.md | `../review/REVIEW.md#findings` | “## Findings”; “Chethan's verdict (genuine / false positive)”; “/ False positive /”; “## Chethan's predictions: found or missed”; “**Missed as a finding.**”; “/ 1 / Chethan's one real approval cleared two filter-rejected postings” | ok |
| packet/09-audit-note.md | CHECKS.txt | `../review/CHECKS.txt` | “read-only checks of the review's findings” | ok |
| packet/09-audit-note.md | REVIEW.md | `../review/REVIEW.md#findings` | “## Findings”; “Chethan's verdict (genuine / false positive)”; “/ False positive /”; “## Chethan's predictions: found or missed”; “**Missed as a finding.**”; “/ 1 / Chethan's one real approval cleared two filter-rejected postings” | ok |
| packet/09-audit-note.md | README.md | `../README.md` | “# Job-Search Agent 5: gate, register, run”; “## Exact commands”; “## What ran” | ok |
| packet/09-audit-note.md | SOURCES.md | `../SOURCES.md` | “# SOURCES: Job-Search Agent 5”; “## What Claude contributed” | ok |
| packet/09-audit-note.md | SIGNOFF.md | `../SIGNOFF.md` | “Sign-off — Job-Search Agent 5”; “Cleared by:”; “Not checked:”; “Signed or withheld:” | ok |
| packet/09-audit-note.md | REVIEW.md | `../review/REVIEW.md#chethans-predictions-found-or-missed` | “## Findings”; “Chethan's verdict (genuine / false positive)”; “/ False positive /”; “## Chethan's predictions: found or missed”; “**Missed as a finding.**”; “/ 1 / Chethan's one real approval cleared two filter-rejected postings” | ok |
| packet/09-audit-note.md | The packet brief | `01-brief.md` | “# 1. Brief” | ok |
| packet/09-audit-note.md | the claim graph | `../evidence/CLAIMS.md` | “26 claims are supported”; “/ R8 /”; “Orphan claim removed” | ok |
| packet/09-audit-note.md | FRICTIONAL.md | `../FRICTIONAL.md` | “executed through Claude Code rather than my own terminal”; “The assignment text arrived last”; “I approved the recovery shortlist knowing both postings were rejected, and the gate acted on it” | ok |
| packet/09-audit-note.md | FILTER_NOTES.md | `../FILTER_NOTES.md` | “OPEN 1: check 3”; “OPEN 2: evaluation item 6” | ok |
| packet/10-transfer-reflection.md | JS3 README | `../../js3-filter-tool-score/README.md` | “of 163 postings collected on 26 November 2026, the filter kept 0” | ok |
| packet/10-transfer-reflection.md | JS4 README | `../../js4-plan-evidence-memory/README.md` | “## Language and toolchain”; “remembers job postings”; “**0 postings were relevant on either day.**” | ok |
| packet/10-transfer-reflection.md | the proposal | `../runs/20261212T093632Z/proposal.md` | “/ Sr. Software Engineer / relevant / 0.1 /”; “Scores are a model judgment”; “b2c6a04c”; “d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97” | ok |
| packet/10-transfer-reflection.md | my refusal | `../state/approvals/20261212T093632Z.jsonl` | “"decision": "refuse"”; “Stack mismatch” | ok |
| packet/10-transfer-reflection.md | JS4 sign-off | `../../js4-plan-evidence-memory/SIGNOFF.md` | “Signed: Chethan Gowda GT, Dec 6 2026”; “By hand (Dec 6, browser)”; “All 4 showed the job as gone”; “The live one closed after the Dec 4 run”; “both come from the same vendor's API” | ok |
| packet/10-transfer-reflection.md | finding 1 | `../review/REVIEW.md#findings` | “## Findings”; “Chethan's verdict (genuine / false positive)”; “/ False positive /”; “## Chethan's predictions: found or missed”; “**Missed as a finding.**”; “/ 1 / Chethan's one real approval cleared two filter-rejected postings” | ok |
| packet/10-transfer-reflection.md | FRICTIONAL | `../FRICTIONAL.md` | “executed through Claude Code rather than my own terminal”; “The assignment text arrived last”; “I approved the recovery shortlist knowing both postings were rejected, and the gate acted on it” | ok |
| packet/10-transfer-reflection.md | a replay | `../controlled-failure/REPLAY-after-fix.json` | “"replay_decision": "refuse"”; “REPLAY” | ok |
| packet/10-transfer-reflection.md | EVALUATION.md | `../evaluation/EVALUATION.md` | “Skip rate: 7/7”; “SYNTHETIC-6-from-5990250” | ok |
| packet/10-transfer-reflection.md | FILTER_NOTES.md | `../FILTER_NOTES.md` | “OPEN 1: check 3”; “OPEN 2: evaluation item 6” | ok |
| packet/10-transfer-reflection.md | the liveness re-checks in the gate | `05-gates.md` | “# 5. Gates” | ok |
| packet/10-transfer-reflection.md | the claim graph | `../evidence/CLAIMS.md` | “26 claims are supported”; “/ R8 /”; “Orphan claim removed” | ok |
| packet/10-transfer-reflection.md | the link check | `LINKS.md` | “# Packet link check”; “## All links” | ok |
| packet/10-transfer-reflection.md | the proposal | `../runs/20261212T093632Z/proposal.md` | “/ Sr. Software Engineer / relevant / 0.1 /”; “Scores are a model judgment”; “b2c6a04c”; “d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97” | ok |
| packet/10-transfer-reflection.md | JS4 sign-off | `../../js4-plan-evidence-memory/SIGNOFF.md` | “Signed: Chethan Gowda GT, Dec 6 2026”; “By hand (Dec 6, browser)”; “All 4 showed the job as gone”; “The live one closed after the Dec 4 run”; “both come from the same vendor's API” | ok |
| packet/10-transfer-reflection.md | EVALUATION.md | `../evaluation/EVALUATION.md` | “Skip rate: 7/7”; “SYNTHETIC-6-from-5990250” | ok |
| packet/10-transfer-reflection.md | gates | `05-gates.md` | “# 5. Gates” | ok |
| packet/10-transfer-reflection.md | RESULT.md | `../controlled-failure/RESULT.md` | “The gate's decision: **refuse**”; “/ 404 /” | ok |
| packet/10-transfer-reflection.md | FILTER_NOTES.md | `../FILTER_NOTES.md` | “OPEN 1: check 3”; “OPEN 2: evaluation item 6” | ok |
| packet/10-transfer-reflection.md | data-boundary gaps | `02-data-boundary.md` | “# 2. Data boundary” | ok |
| packet/10-transfer-reflection.md | action-surface mismatch | `03-action-surface-map.md` | “# 3. Action-surface map” | ok |
| FILTER_NOTES.md | FILTER.md | `../js3-filter-tool-score/FILTER.md` | “Persona: Arjun Mehta”; “Version: v1.4”; “Senior" or "Lead"” | ok |
| FILTER_NOTES.md | RULE_CHANGES.md | `../js3-filter-tool-score/audit/RULE_CHANGES.md` | “# Rule changes after measuring” | ok |
| FILTER_NOTES.md | evidence/filter-checks-b2c6a04c.txt | `evidence/filter-checks-b2c6a04c.txt` | “check 3: pass; matched []; note not a Senior/Lead title”; “stated years (min_years): 2” | ok |
| FILTER_NOTES.md | the run's proposal | `runs/20261212T093632Z/proposal.md` | “/ Sr. Software Engineer / relevant / 0.1 /”; “Scores are a model judgment”; “b2c6a04c”; “d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97” | ok |
| FILTER_NOTES.md | EVALUATION.md | `evaluation/EVALUATION.md` | “Skip rate: 7/7”; “SYNTHETIC-6-from-5990250” | ok |
