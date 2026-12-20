# Plan — API Impact

> Drafted 2026-12-20 by Claude Code from the repo's own files, commits and run folders, after the
> code was built. It describes the flow as implemented in `src/` at commit `61f1bce2` plus
> amendment A2, not a plan written before the build. The owner has not yet reviewed this draft.
> Rules are in [`CONTRACT.md`](../../CONTRACT.md); evidence is in [`evidence.md`](evidence.md).

## Steps and dependencies

Each step depends only on the steps before it. Code decides every transition; the model only
returns text in step 5.

```mermaid
flowchart TD
  A[1 Inputs: --repo, --old-spec, --new-spec] --> B[2 Spec diff: change records]
  B --> C[3 Config + scratch copy]
  C --> D[4 Scanner: confirmed locations]
  D --> E[5 Fix loop, one location at a time]
  E --> F[6 Final checks: tsc + bun test]
  F --> G[7 Stop condition: ready / partial / blocked]
  G --> H[8 Diff + SHA-256]
  H --> I[9 Human gate]
  I -->|approve| J[10 Publish: recompute hash, then dry-run print or draft PR]
  I -->|refuse| K[Scratch copy deleted]
  I -->|defer| L[Run stops, log and state kept]
```

| # | Step | Code | Needs | Produces |
|---|---|---|---|---|
| 1 | Read arguments | `src/cli.ts` | command line | run options, run id |
| 2 | Spec diff | `src/spec-diff.ts` | old and new spec | change records, each `fix`, `refuse` or `ignore` |
| 3 | Config and scratch copy | `src/config.ts`, `makeScratch` in `src/run.ts` | `api-impact.config.json` in the repo | scratch copy with the new spec at `openapi.yaml` |
| 4 | Scanner | `src/scanner.ts` (ts-morph) | scratch copy, config, change records | locations (file, line, text, change id) |
| 5 | Fix loop | `src/agent.ts`, `src/model.ts` | locations, model (live `claude -p` or `--replay`) | one-line edits in the scratch copy, outcomes |
| 6 | Final checks | `src/checks.ts` | edited scratch copy | `tsc --noEmit` and `bun test` results |
| 7 | Stop condition | `src/status.ts`, `src/run.ts` | rescan, outcomes, checks | status |
| 8 | Diff | `src/diff.ts` | repo vs scratch copy | unified diff, SHA-256 |
| 9 | Gate | `src/gate.ts` | status, outcomes, checks, diff | `approval.json` |
| 10 | Publish | `publish` in `src/gate.ts` | approval, recomputed diff | dry-run print, or branch + draft PR in the sandbox repo |

## Evidence on each edge

What a reader can check for each step, in the run folder `runs/<runId>/`:

| Edge | Evidence written | Example |
|---|---|---|
| 1 → 2 | `log.txt` lines `old spec:`, `new spec:`, `model:` | `runs/20261220-081520-6ec4/log.txt` |
| 2 → 3 | `log.txt` `spec diff: N change(s)` and one `[class] id — detail` line per change; `state.json` `changes` | same run: 2 `[fix]` changes |
| 3 → 4 | `log.txt` `scratch copy:` and `new spec placed at openapi.yaml` | same run |
| 4 → 5 | `log.txt` `scanner: N location(s)` with each `file:line [change] text`; `state.json` `locations` | same run: 4 locations |
| 5 (each attempt) | `model/<n>.json` (prompt, response, date); `log.txt` `attempt N: applied "before" -> "after"`, `BLOCKED citation …; no file changed`, `model refused: …` or `refused by rule (R5.1)`; `tsc after edit: pass/fail` | `runs/eval-held-out-2026-12-20T08-03-59-683Z/07-rename-error-message/log.txt` (a model refusal on attempt 2) |
| 6 → 7 | `log.txt` `final checks: tsc pass|FAIL, tests pass|FAIL`; `state.json` `checks` | `runs/eval-dev-2026-12-20T09-38-55-934Z/11-remove-user-role/log.txt` (tests FAIL) |
| 7 → 8 | `log.txt` `stop condition: rescan finds N fix-class location(s) (M refused), tsc …, tests … -> status`; `state.json` `status`, `rescanRemaining`, `refusedChanges` | every run folder |
| 8 → 9 | `diff.patch`; `state.json` `diffSha256` | `shasum -a 256 runs/20261220-081520-6ec4/diff.patch` gives `939a22ef…4573` |
| 9 → 10 | `approval.json` (decision, diff SHA-256, timestamp, approver); `log.txt` `gate: <decision> (diff SHA-256 …)` | `runs/20261220-081520-6ec4/approval.json` |
| 10 | `log.txt` `publish: draft PR opened` or `publish: not published (reason)`; terminal output | `runs/20261220-081520-6ec4/console.txt` (owner's terminal, PR URL) |

## Stop and refusal paths

Every path below is in the code; the "Seen in" column names a run folder only where that path
actually ran.

| Where | Condition | What happens | Seen in |
|---|---|---|---|
| 1 | run id already has a `state.json` | error before any log line | code only; no test and no run |
| 2–5 | any error (unreadable spec, invalid config, replay file missing, live call not confirmed, `claude -p` non-zero exit) | `log.txt` gets `run stopped: <message>`; scratch copy removed unless `--keep`; no gate | not run; tests cover a missing replay response and an unconfirmed live call (`tests/r08-model.test.ts`) |
| 5 | location belongs to a `refuse`-class change (property removed, type changed, other) | marked refused by rule (R5.1); no model call | dev 11, held-out 12 |
| 5 | model answers `{"refuse": …}` | location refused with the model's reason; if the location was already fixed, the refusal is recorded as `refusalAfterFix` (A2/H5) | held-out 07 (before A2, so it was not recorded then) |
| 5 | answer is not valid JSON | attempt fails and counts against the budget | tests only (`tests/r05-fix-loop.test.ts`) |
| 5 | citation check fails (A2: `after` has a line break; file outside scratch, under `testDirs` or `node_modules`; line missing; `before` differs; not the location asked about) | `BLOCKED citation …; no file changed`; counts as an attempt | SEEDED controlled failure (line missing, `before` differs) |
| 5 | `tsc` after an edit shows errors on that location | errors fed back on the next attempt | held-out 07 attempt 1 |
| 5 | 2 attempts on a location, or 20 model calls in the run | unfinished locations marked refused (R5.6) | SEEDED controlled failure (2 attempts each) |
| 7 | `tsc` or `bun test` fails, or fix-class locations remain unaccounted for | status `blocked` | dev 11, held-out 12, SEEDED controlled failure |
| 7 | any refusal, or any `refuse`-class change even with no location (A2/H3) | status `partial` (unless blocked) | not seen in a live run: every run with a refusal was also blocked |
| 9 | status `blocked` | gate offers refuse or defer only | dev 11, held-out 12, SEEDED |
| 9 | stdin is not an interactive terminal (A2/M5) | approve is not offered; an answer outside the choices is recorded as defer | `runs/replay-dry-run-08/console.txt` (piped `approve`, recorded `defer`) |
| 9 | `--auto-defer` (evaluation only) | defer recorded without asking | every evaluation case |
| 10 | recomputed diff hash differs from the approved hash | `STOP: …`; no GitHub call | tests only (`tests/r07-gate.test.ts`) |
| 10 | empty diff, or branch equals the base branch | not published | code only (`publish` in `src/gate.ts`); no test and no run |
| 10 | `--dry-run` | prints branch, PR title, body and diff; no GitHub call | tests; a pre-A2 run with piped approve (output not saved) |

What a refusal leaves: refused locations stay unedited, appear at the gate with their reason,
and keep the run at best `partial`. Nothing in the code turns a refusal into an edit.
