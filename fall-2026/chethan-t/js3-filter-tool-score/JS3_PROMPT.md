Ignore my earlier partial prompt. It got cut off.

STEP 0: Create FILTER.md in the JS3 folder with EXACTLY the content between the
markers below (no edits), and commit it ALONE with the message "FILTER.md v1, written
before build". Then save this whole message as JS3_PROMPT.md and commit it. If
ASSIGNMENT.md is not in the folder, ask me to paste the assignment and stop.

<<<FILTER.md START
# FILTER.md — Job-Search Agent 3

Version: v1 (written before any JS3 code)

Persona: Arjun Mehta, ~3 years frontend-focused SWE (Angular, TypeScript), needs sponsorship + E-Verify.

## 1. The filter

A posting is `relevant` only if all 6 checks pass. Matching is case-insensitive, on whole words, with HTML removed from the description.

| # | Check | Rule | Why |
|---|---|---|---|
| 1 | Role | Title contains "software engineer", "software developer", "full stack engineer", "full stack developer", "frontend engineer", "frontend developer", "SDE", or "SWE". | The title is the clearest signal of what the job is, and Arjun only applies for SWE, frontend, and full-stack roles. |
| 2 | Seniority | Fail if title contains "Staff", "Principal", "Manager", or "Director". | These roles expect far more than 3 years or people management. |
| 3 | Experience | Only for "Senior" or "Lead" titles: pass if the smallest stated years of experience is 3 or less; fail if more, or if none is stated. | "Senior" means different things at different companies, so the stated years decide whether a 3-year engineer qualifies. |
| 4 | Location | Location names a US place. | Arjun can only work in the US on OPT. |
| 5 | Work authorization | Fail if the description says no sponsorship, citizenship required, or clearance required. Otherwise pass. | He needs sponsorship and an E-Verify employer, so an explicit exclusion means he can't be hired. |
| 6 | Topic | Description contains at least 1 of: Angular, TypeScript, JavaScript, React, frontend, Node.js, Python, FastAPI, PostgreSQL, REST, UI. | One stack word shows the work touches what he knows. One is enough because postings list their stack unevenly. |

## 2. Evidence rules

Each claim in a shortlist justification is labeled against the posting text only:

- **Supported**: the posting says it (quote the sentence).
- **Contradicted**: the posting says the opposite.
- **Insufficient**: the posting doesn't say it either way. A keyword match alone is not support.

The agent says **"I cannot tell"** when a claim is insufficient. Example: a posting silent on sponsorship passes check 5, but the claim "sponsors visas" is insufficient.

## 3. Expected sources

| Board | Platform | Title | Location | Description |
|---|---|---|---|---|
| ATLAS SP (`atlassp`) | Greenhouse | `title` | `location.name` | `content` |
| HubSpot (`hubspotjobs`) | Greenhouse | `title` | `location.name` | `content` |
| Analytic Partners (`analyticpartners`) | Lever | `text` | `categories.location` | `descriptionPlain` + `lists` |

- Missing description or location → the posting goes to a **cannot tell** list for me to review.
- A board fails to load → the report says "<board> not collected" and the run continues with the others.

## 4. Wrong versions (tests must catch all 3)

- **W1:** Topic words match inside other words ("UI" matches "build").
- **W2:** Silence counts as support ("sponsors visas" labeled supported when the posting never mentions sponsorship).
- **W3:** Ranking by number of topic words, so long, repetitive postings outrank better fits.
FILTER.md END>>>

Then build INFO7375 Job-Search Agent 3. Do NOT change FILTER.md after step 0. If you
think a rule is wrong, tell me and stop.

Context:
- Python. Claude calls use headless `claude -p` from a neutral folder outside the repo,
  never an API key.
- Start from my JS2 collector (Reallocation Engine fork, branch js2-chethan-t). It
  collects ATLAS SP (Greenhouse atlassp), HubSpot (Greenhouse hubspotjobs), and
  Analytic Partners (Lever analyticpartners).
- Folder: fall-2026/<same name as my JS2 folder>/js3-filter-tool-score/
- Persona Arjun Mehta (fictional). No real résumé, credentials, or caches. Add .gitignore.
- Commit in small steps with clear messages.

Phase 1:
1. filter.py: implement FILTER.md exactly: 6 checks, whole-word case-insensitive,
   HTML stripped, Lever field mapping, "cannot tell" list for missing
   description/location, "<board> not collected" if a board fails. Record the failed
   check and matched words for each posting.
2. tests/: catch W1, W2, W3 from FILTER.md, plus missing-field and board-failure cases.
   Each test fails on the wrong version and passes on the real one.
3. Run the filter on all JS2 postings. Save results.json with counts per board.
4. Blank sheets for ME. Do NOT fill or suggest verdicts:
   - audit/audit_sheet.csv: 30+ random rejects (fixed, recorded seed), the closest calls
     (failed exactly one check), and 10 random kept. Columns: id, board, title, url,
     filter_verdict, failed_check, matched_words, my_verdict, my_note.
   - labels/label_sheet.csv: ~40 postings, mixed kept and rejected, fixed dev/heldout
     split. Columns: id, board, title, url, split, my_label.
5. STOP. Tell me the sheets are ready and how many rows each has.
