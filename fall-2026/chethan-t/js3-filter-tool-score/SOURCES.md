# SOURCES — Job-Search Agent 3

## Executive summary

This lists everything JS3 was built from or relied on: earlier code, the
repository's own scorer, public job-board interfaces, protocol documents, the
third-party server that was evaluated, and the tools used. Read it to trace any
part of the work back to where it came from. Nothing here was copied without
being named, and sources that were *not* used are not listed as if they were.

## From this repository

| Source | What it is | How JS3 used it |
|---|---|---|
| `fall-2026/chethan-t/js2-loop-tools-diff/agent/fetch.py`, `policy.py` (branch `js2-chethan-t`, head `d5320e4`) | Chethan's JS2 collector: host allow-list, GET only, no redirects | **Copied unchanged** to `collector/fetch.py`, `collector/policy.py` |
| JS2 raw-file format (`agent/run.py`) | `{"board","url","run_at","attempts":[…]}` | Reused by `collector/collect.py` so `filter.py` reads JS2 and JS3 collections alike |
| `scripts/score/role-scorer.mjs` (Bayesian Role Scorer, book Ch.11) | The repo's role scorer, with weights and thresholds annotated with their provenance | **Reused unchanged** through its CLI; all its numbers are "inherited" in `score/SCORE.md`. Chapter 11 itself was not read: the numbers' provenance comes from the scorer's own comments. |
| `scripts/conformance.mjs` | The repo's JSON/YAML/JS conformance check | Run on JS3's JSON files and on the whole repo |
| `.claude/hooks/archive-guard.sh`, `conformance-check.sh` | Repo hooks (no-delete rule, conformance on stop) | Made executable on 2026-11-26; they ran from then on |
| `SNICKERDOODLE.md`, `AGENTS.md` | Repo constitution and agent rules | Followed: executive summaries, labeling judgments, never inventing a number |

## Written by Chethan

| Source | Commit |
|---|---|
| `FILTER.md`: v1 `c1f457f`, v1.1 `80aff12`, v1.2 `01393c9`, v1.3 `d1647e4`, v1.4 `4ef2b80` | each committed alone |
| `JS3_PROMPT.md` (build instructions) | `d3dac38` |
| Audit verdicts and relevance labels (`audit/audit_sheet.csv`, `labels/label_sheet.csv`) | `2461157` |

## External data and documents

| Source | Used for |
|---|---|
| Greenhouse Job Board API: `GET https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true` (<https://developers.greenhouse.io/job-board.html>) | ATLAS SP and HubSpot postings, collected 2026-11-26T03:43:43Z; fields `id`, `title`, `absolute_url`, `location.name`, `content` |
| Lever Postings API: `GET https://api.lever.co/v0/postings/{company}?mode=json` | Analytic Partners postings, same collection; fields `id`, `text`, `hostedUrl`, `categories.location`, `descriptionPlain`, `lists`, `additionalPlain` |
| MCP specification 2025-11-25, Server › Tools (<https://modelcontextprotocol.io/specification/2025-11-25/server/tools>) | The error-handling rules (tool execution errors vs protocol errors) and the rule that tool annotations are untrusted. Read on 2026-11-26 by a fetch subagent; quoted in `server/EVALUATION.md` |
| `mcp-server-fetch` 2026.11.18, from github.com/modelcontextprotocol/servers (`src/fetch`), installed from PyPI with `uvx` | The evaluated third-party server. Declared behavior came from its README (the package description of that same version) and its `tools/list` output. Its source was not reviewed line by line. |
| Claude Code 2.1.332 (`claude --help`, `claude mcp add`, `claude -p`) | Headless Claude calls for `fit`; the real client session against the JS3 server |

## Tools

Python 3.13.9 (standard library only for JS3 code), pytest 8.4.2, Node.js v25.8.1
(to run the inherited scorer), uv/uvx 0.13.6, Claude Code 2.1.332 with model
`claude-sonnet-5-5` for scoring, Apple Numbers (Chethan's sheets, exported to CSV by
AppleScript), git.

## Not used

No API key. No MCP SDK in the JS3 server. No real résumé, contacts, or private data:
the persona Arjun Mehta is fictional. No DOL / H-1B records.
