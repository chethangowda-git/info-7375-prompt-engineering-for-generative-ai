# 3. Action-surface map

## Executive summary

This lists every action the agent can take in the world, which code takes it, and what limits it. Read it to see the whole reach of the agent on one page: if an action is not here, the agent cannot do it.

The agent can read two job-board websites, ask Claude for a fit score, and write files in its own folder. The one action that depends on Chethan's approval is writing the approved shortlist file; even that applies to nothing outside the folder. One mismatch was found: four of the folders it writes are outside the write policy's list.

## Actions

| Action | Code | Limit | Used on Dec 12 |
|---|---|---|---|
| HTTP GET to a job board | `agent/fetch.py`, checked by `agent/policy.py` | 2 hosts, HTTPS, GET only, no redirects ([JS2 PERMISSIONS.md](../../js2-loop-tools-diff/PERMISSIONS.md)); at most 200 per run ([JS4 PLAN.md §5](../../js4-plan-evidence-memory/PLAN.md#5-budgets-per-run)) | 82 (real run), 5 (evaluation), 3 (controlled failure), 2 (gate check) |
| Ask Claude for a fit score: **sends posting text to Anthropic** | JS3 `score/score.py` via `agent/js3.py`, through `claude -p` | only for postings that pass the filter; sends the redacted title, location and first 6,000 characters of the description; no tools; at most 50 per run; the answer ranks, never decides ([REGISTER.md](../REGISTER.md), Data) | 1 |
| Write files | `agent/run.py`, `gate/*.py` | see below | yes |
| Record an approval or refusal | [gate/approve.py](../gate/approve.py) | run by Chethan; nothing written unless the typed fingerprint matches | 2 (Chethan) |
| **Write the approved shortlist** (the gated action) | [gate/check.py](../gate/check.py) | only after a valid approval and a live, unchanged re-check of every posting | 1 (the recovery) |

## Never

Apply, email, message, log in, send a draft, fetch outside the allow-list, store another person's data, use Chethan's real résumé: [REGISTER.md](../REGISTER.md), section "Never". No code in `agent/` or `gate/` has a way to do any of these. The agent's own network calls are the GETs in `agent/fetch.py`; the one other outbound path is `claude -p`, which sends posting text to Anthropic for the fit score (corrected Dec 14, review finding 9).

## Where it writes

| Folder | Written by | Under the write policy? |
|---|---|---|
| `state/`, `jobs/` | run, gate, demos | yes (`policy.check_write`) |
| `runs/` | JS4 `agent/run.py` | **no**: written directly (as in JS4) |
| `evaluation/`, `demos/`, `controlled-failure/` | `gate/evaluate.py`, `gate/demos.py` | **no**: written directly |

The write policy ([JS2 PERMISSIONS.md](../../js2-loop-tools-diff/PERMISSIONS.md)) names only `state/` and `jobs/`. The other four folders are inside this folder and hold reports, but the policy does not check them. Found while writing this map; not fixed.
