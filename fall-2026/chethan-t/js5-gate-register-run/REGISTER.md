# REGISTER.md — Job-Search Agent 5 AI-use register

## Data
| Data | Label | Stored | Kept until | Deleted by |
|---|---|---|---|---|
| Board API responses (HubSpot, ATLAS SP, Analytic Partners) | public | runs/, state/ in the repo | grades are final (Jan 2027) | deleting the folders and committing |
| Arjun Mehta persona and résumé JSON | synthetic | repo | kept (fictional) | — |
| Chethan's hand labels, verdicts, sign-offs | personal (Chethan's) | repo | kept as coursework | Chethan decides |
| Claude Code session transcripts | personal | Chethan's Mac only, never committed | grades are final | deleting the ~/.claude project logs |
| Chethan's real résumé | personal | Chethan's Mac only, never in the repo or the agent | — | — |
| Posting text sent to Claude for the fit score (added Dec 14, review finding 9) | public (redacted posting: title, location, first 6,000 characters of the description) | sent to Anthropic through `claude -p` under Chethan's Claude Code login, only for postings that pass the filter (1 on Dec 12); only the score comes back into the repo | under Anthropic's terms, not this repo's | outside this repo's control |

## Owners
- Decides what the agent may do: Chethan only.
- Can pause it: Chethan, by creating a `PAUSE` file in the folder; the agent then refuses to run. The instructor can ask him to stop, and he creates the file.

## Never
- Apply, email, message, or log in anywhere.
- Send any draft without Chethan.
- Fetch outside the allow-list (the board APIs only).
  (Added Dec 14: the board-API limit covers fetching. Posting text is also *sent* to Anthropic through `claude -p` for the fit score; see the last row of Data.)
- Store another person's data: recruiter names, emails, and phone numbers in postings are removed before saving.
- Use Chethan's real résumé.

## People
- Chethan: consents by running it; only his judgments are stored, never his real résumé.
- Recruiters or employees named in postings: they have not consented, so their names, emails and phones are removed before saving.
- Arjun Mehta: fictional. A simulated person is not consent.
- Contesting a result: an employer who thinks a posting was mislabeled (for example, marked gone while live) can open an issue on the GitHub repo; Chethan reviews it and corrects the record.

## Deferral case
A posting says "must be authorized to work in the US without sponsorship, now or in the future." Whether that excludes someone on OPT is not the agent's call: it stops and asks the DSO.
