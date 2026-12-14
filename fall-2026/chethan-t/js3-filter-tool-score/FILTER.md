# FILTER.md — Job-Search Agent 3

Version: v1.4 (v1 and v1.1 written before any JS3 code; v1.2 to v1.4 changed after measuring)

Persona: Arjun Mehta, ~3 years frontend-focused SWE (Angular, TypeScript), needs sponsorship + E-Verify.

## 1. The filter

A posting is `relevant` only if all 6 checks pass. Matching is case-insensitive, on whole words, with HTML removed from the description.

| # | Check | Rule | Why |
|---|---|---|---|
| 1 | Role | Title contains "software engineer", "software developer", "full stack engineer", "full stack developer", "frontend engineer", "frontend developer", "SDE", or "SWE". | The title is the clearest signal of what the job is, and Arjun only applies for SWE, frontend, and full-stack roles. |
| 2 | Seniority | Fail if title contains "Staff", "Principal", "Manager", or "Director". | These roles expect far more than 3 years or people management. |
| 3 | Experience | Only for "Senior" or "Lead" titles: pass if the smallest stated years of experience is 3 or less; fail if more, or if none is stated. | "Senior" means different things at different companies, so the stated years decide whether a 3-year engineer qualifies. |
| 4 | Location | Location names a US place: it contains "United States", "USA", "U.S.", a US state name, or a US state code after a comma (like "Boston, MA"). "Remote" with no country goes to the **cannot tell** list. | Arjun can only work in the US on OPT. |
| 5 | Work authorization | Fail if the description says no sponsorship, citizenship required, or clearance required: it contains any of "unable to sponsor", "will not sponsor", "not able to sponsor", "no sponsorship", "without sponsorship", "U.S. citizen", "US citizenship", "security clearance", "not eligible for visa sponsorship", "not eligible for sponsorship". Otherwise pass. | He needs sponsorship and an E-Verify employer, so an explicit exclusion means he can't be hired. |
| 6 | Topic | Description contains at least 1 of: Angular, TypeScript, JavaScript, React, frontend, Node.js, Python, FastAPI, PostgreSQL, REST API, REST APIs, RESTful, UI. | One stack word shows the work touches what he knows. One is enough because postings list their stack unevenly. |

Written rules for checks 3 and 4 (v1.2):

- **Stated years (check 3):** a number (digits or one..ten), optionally followed by "+", or a range like "3-5" or "3 to 5", followed by "years" or "yrs" and then the word "experience" later in the same sentence (within 60 characters). The smallest such number is used.
- **"Remote" with no country (check 4):** the location contains the word "Remote" and nothing else but punctuation once "Remote" is removed.
- **REST (check 6, v1.4):** "REST API" and "REST APIs" match as whole words, case-insensitive. "RESTful" matches as a whole word **case-sensitive only**, so the adjective "restful" does not match. It is the one case-sensitive word in the filter.

## 2. Evidence rules

Each claim in a shortlist justification is labeled against the posting text only:

- **Supported**: the posting says it (quote the sentence).
- **Contradicted**: the posting says the opposite.
- **Insufficient**: the posting doesn't say it either way. A keyword match alone is not support.

Support phrases for the claim "sponsors visas" (v1.2): a sentence supports it only if it contains one of "will sponsor", "visa sponsorship is available", "visa sponsorship available", "sponsorship is available", "we sponsor visas", "offer visa sponsorship", "provide visa sponsorship".

The agent says **"I cannot tell"** when a claim is insufficient. Example: a posting silent on sponsorship passes check 5, but the claim "sponsors visas" is insufficient.

## 3. Expected sources

| Board | Platform | Title | Location | Description |
|---|---|---|---|---|
| ATLAS SP (`atlassp`) | Greenhouse | `title` | `location.name` | `content` |
| HubSpot (`hubspotjobs`) | Greenhouse | `title` | `location.name` | `content` |
| Analytic Partners (`analyticpartners`) | Lever | `text` | `categories.location` | `descriptionPlain` + `lists` + `additionalPlain` |

- Missing description or location → the posting goes to a **cannot tell** list for me to review.
- A board fails to load → the report says "<board> not collected" and the run continues with the others.

## 4. Wrong versions (tests must catch all 3)

- **W1:** Topic words match inside other words ("UI" matches "build").
- **W2:** Silence counts as support ("sponsors visas" labeled supported when the posting never mentions sponsorship).
- **W3:** Ranking by number of topic words, so long, repetitive postings outrank better fits. The correct ranking counts each topic word once, no matter how often it repeats; the wrong version counts every repeat.

v1.1: defined US place, check 5 phrases, W3 correct ranking, Remote = cannot tell.

v1.2: removed 'able to sponsor' (false friend), added Lever additionalPlain, approved Claude's years and Remote interpretations.

v1.3: added 'not eligible for (visa) sponsorship' to check 5; found missing on Analytic Partners 006928a3.

v1.4: REST narrowed to REST API(s) / RESTful (case-sensitive); 13 of 14 old matches were the word 'rest'; 'REST API' alone missed the plural.
