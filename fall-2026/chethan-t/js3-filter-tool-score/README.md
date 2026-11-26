# Job-Search Agent 3: filter, tool server, score

## Executive summary

JS3 takes job postings from three company job boards and runs them through a
written filter, a scorer, and a small tool server. It does this for a fictional job
seeker, Arjun Mehta, a frontend-focused software engineer on a student work visa.
The filter applies six plain rules: role, seniority, experience, US location, no
sponsorship refusal, and stack words. The scorer reuses the Reallocation Engine's
existing role scorer, with one Claude judgment of fit. The tool server lets
Claude Code, or any compatible client, ask for a posting's verdict and score.

What happened: of 163 postings collected on 26 November 2026, the filter kept 0.
Chethan's hand check agreed with all 31 rejects he audited. His relevance labels,
though, marked 1 rejected posting as relevant, so the filter is stricter than his
own judgment. The scorer could be measured only on that 1 relevant example, so its
results are hints, not findings. Everything below says exactly what ran.

Build history: branch js3-chethan-t in https://github.com/chethangowda-git/the-reallocation-engine, commits c1f457f..8eddfb0.

## Run record

- Language: **Python 3.13.9**. JS3 code uses only the standard library.
- Toolchain: pytest 8.4.2 · Node.js v25.8.1 (inherited scorer) · uv/uvx 0.13.6 · Claude Code 2.1.332 (`claude -p`, model `claude-sonnet-5-5`) · mcp-server-fetch 2026.11.18 (evaluated only)
- Branch: `js3-chethan-t` (from `js2-chethan-t` @ `d5320e4`), not pushed
- Persona: Arjun Mehta, fictional (`FILTER.md`, `score/profile.arjun.json`)

## Layout

| Path | What |
|---|---|
| `FILTER.md` | The filter's rules. Written and changed only by Chethan (v1.4). |
| `JS3_PROMPT.md` | Build instructions |
| `collector/` | `fetch.py`, `policy.py` copied unchanged from JS2; `collect.py` fetches each board once |
| `config/boards.json` | The three boards (Greenhouse with `?content=true`) |
| `jobs/raw/` | Raw responses, 2026-11-26T03:43:43Z |
| `filter.py`, `results.json` | The filter and its output |
| `make_sheets.py`, `audit/`, `labels/` | Fixed-seed sheets, Chethan's verdicts, `AUDIT.md`, `RULE_CHANGES.md` |
| `shortlist/SHORTLIST.md` | Empty shortlist; the claim method shown on 3 closest rejects |
| `score/` | `score.py`, runs, `metrics.json`, `SCORE.md` |
| `server/` | `server.py`, real-session transcripts, `eval/` (driver and transcripts), `EVALUATION.md` |
| `tests/` | `test_filter.py`, `test_server.py`, `wrong_versions.py` |
| `SIGNOFF.md`, `SOURCES.md`, `FRICTIONAL.md` | Drafts for Chethan |

## Exact commands

From this folder (`fall-2026/chethan-t/js3-filter-tool-score/`) unless noted:

```bash
# tests (no network, no Claude)
python3 -m pytest -q                          # 88 passed

# collect (network: boards-api.greenhouse.io, api.lever.co only)
python3 -m collector.collect                  # writes jobs/raw/<board>-<stamp>.json

# filter (reads the newest raw file per board)
python3 filter.py                             # writes results.json

# sheets (fixed seeds 7375 / 7376; verdict columns left blank)
python3 make_sheets.py

# score the heldout labels (each run = 20 claude -p calls from $TMPDIR/js3-neutral)
python3 score/score.py run B0                 # also: B0-repeat, C1, C2, C3, C4
python3 score/score.py metrics                # writes score/metrics.json

# tool server by hand: one JSON-RPC message per line on stdin
python3 server/server.py

# register it with Claude Code from an empty folder outside the repo, then use it
cd "$TMPDIR/js3-neutral"
claude mcp add js3-score -- python3 <absolute path>/server/server.py
claude -p "Use the score_posting tool for posting id 8208410 …" \
  --tools "" --allowedTools "mcp__js3-score__score_posting" --no-session-persistence

# evaluate both servers with the same driver
python3 server/eval/drive.py js3-score -- python3 server/server.py
cd "$TMPDIR/js3-neutral" && python3 <absolute path>/server/eval/drive.py fetch -- \
  uvx mcp-server-fetch --no-readability-js --port-for-cases=8765   # needs a 127.0.0.1:8765 decoy server

# repo conformance (from the repo root)
node scripts/conformance.mjs fall-2026/chethan-t/js3-filter-tool-score/results.json
```

## What actually ran

| Step | Result | Commit |
|---|---|---|
| Collection, 2026-11-26T03:43:43Z | All 3 boards HTTP 200: ATLAS SP 0, HubSpot 141, Analytic Partners 22 postings | `3172a3e` |
| Filter v1.1 / v1.2 / v1.3 / v1.4 | 0 relevant, 163 rejected, 0 cannot tell, each time. v1.3 changed one posting's failed checks. v1.4 (REST narrowed) made 13 "rest" postings also fail check 6. | `2307ae0`, `601f697`, `e985c2b`, `02b870a` |
| Tests | 88 passed | `a1816e8`, `089974d`, `02b870a` |
| Audit | 31 rows, 31 agree (drawn and judged under v1.3, kept as drawn) | `2461157`, `c98e085` |
| Labels | 40 rows: 39 not relevant, 1 relevant (heldout). 8112940 corrected to not relevant. | `2461157`, `5db26d4` |
| Shortlist | Empty (0 kept); method on 3 closest rejects picked under v1.3; 21 claim labels reviewed and accepted by Chethan, Nov 26 2026 | `2e0d243` |
| Scorer | 6 configurations on 20 heldout postings; 80 Claude calls, 0 errors. Chethan kept the inherited baseline (B0); C2 inconclusive. | `de80c58`, `3d332eb`, `428e429`, `ed9e26b` |
| Server | Real Claude Code sessions: 0.1.0 (2 calls) and, after the bad-arguments fix, 0.1.1 (3 calls). Transcripts unedited. | `449b4de`, `0acb63c`, `089974d`, `53bcafa` |
| Evaluation | JS3 server and fetch 2026.11.18, same driver; trust decisions by Chethan | `0d948a1`, `b56d84a`, `3557c46` |
| Sign-off | Signed by Chethan | (this push) |

Not run: the collector's retry path (there is none), the fetch server's default
(Node.js) configuration, any scoring of the 143 postings outside the heldout split.
