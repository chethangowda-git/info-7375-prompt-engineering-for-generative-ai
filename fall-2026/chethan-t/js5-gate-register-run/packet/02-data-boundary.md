# 2. Data boundary

## Executive summary

This says which data the agent touches, whose it is, where it is kept, and what is removed before anything is saved. Read it to know what is safe to publish in this public repository and what never enters it.

Only public job-board data and a fictional persona are in the repository. Chethan's own decisions are stored because they are coursework; his real résumé and the chat transcripts stay on his Mac. Emails, phone numbers, recruiter tags, and names after words like "Recruiter:" are removed from postings before saving: the Dec 12 run removed 4 email addresses. Two gaps are recorded below.

## The rules

The labels, storage, retention and deletion for each kind of data are in [REGISTER.md](../REGISTER.md), section "Data". In short:

| Data | Label | In this repo? |
|---|---|---|
| Board API responses | public | yes, redacted, in `jobs/raw/`, `runs/`, `state/` |
| Arjun Mehta persona | synthetic | yes (fictional) |
| Chethan's verdicts, refusals, approvals | personal (his) | yes, as coursework (`state/approvals/`) |
| Claude Code transcripts | personal | no |
| Chethan's real résumé | personal | no, and never given to the agent |
| Posting text sent to Claude for the fit score | public (redacted) | no: it goes to Anthropic through `claude -p`; only the score comes back (added Dec 14) |

## What the code enforces

- **Hosts:** two only, `boards-api.greenhouse.io` and `api.lever.co`, HTTPS GET, no redirects: [JS2 PERMISSIONS.md](../../js2-loop-tools-diff/PERMISSIONS.md) (copied unchanged into this folder as `agent/policy.py` and `agent/fetch.py`).
- **Removal before saving:** [gate/redact.py](../gate/redact.py) runs on every board response before it is written or filtered ([gate/run.py](../gate/run.py), `fetch_watcher`). The Dec 12 run's counts are in [gate.json](../runs/20261212T093632Z/gate.json): 4 emails, all from Analytic Partners. The removed values are not stored anywhere.
- **Pause:** a file named `PAUSE` in this folder stops the run, the gate check, the evaluation and the demos ([gate/pause.py](../gate/pause.py)).

## Gaps (found, not fixed)

1. **Names without a cue word are not removed.** A recruiter's name in a signature line, with no "Recruiter:" or "Contact:" before it, would be saved. Stated in [gate/redact.py](../gate/redact.py) ("Known limit").
2. **The evaluation reads JS4's saved responses, which were saved before redaction existed.** They stay in the JS4 folder; the evaluation redacts what it reads but does not rewrite those files. A scan in the Claude Code session on Dec 12 found no emails or phone numbers in them; that scan's output was not saved, so it is a statement, not a record.
