# API Impact

When a backend's OpenAPI spec changes, API Impact finds the frontend code that breaks, has
Claude propose a one-line fix for each confirmed location, checks every fix in code and with
`tsc` and the frontend's tests, and opens a **draft** pull request only after the owner
approves the exact diff.

```
old + new OpenAPI spec -> spec diff (code) -> scanner (code, ts-morph) -> fix loop
(Claude proposes JSON; code checks the citation, applies one line, runs tsc; retry or refuse)
-> final tsc + bun test -> human gate on the diff's SHA-256 -> draft PR in the sandbox repo
```

## Demo

- Recording: [Google Drive](https://drive.google.com/file/d/1KFzwkEhRYngSeMT4KdUTzcH7NWSDEL3K/view?usp=sharing)
- Filename: `api-impact-demo-final.mp4`
- SHA-256: `7a85e5245b483e843e566b235c3f932bf86326d9846dfe5ae36d9a2bf0e465de`
- Duration: 2:10 (130.12 s, read with `ffprobe`)

A scripted terminal recording made with [VHS](https://github.com/charmbracelet/vhs) from
[`demo/demo.tape`](demo/demo.tape). It replays real saved model answers from the dev eval run
(labeled on screen) with `--dry-run`, so it makes no model call and no GitHub call. The narration is
typed on screen as first-person `#` comments; the video has no audio track. The MP4 is not in git.

## Install and quick start (fresh clone)

No Claude or GitHub login is needed for this path. Install [Bun](https://bun.sh) first, then
**open a new terminal after installing Bun** so that `bun` is on your PATH.

```bash
git clone -b api-impact-chethan-t https://github.com/chethangowda-git/info-7375-prompt-engineering-for-generative-ai.git
cd info-7375-prompt-engineering-for-generative-ai/fall-2026/chethan-t/final-project
bun install
(cd fixtures/app && bun install)
bun test
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/08-rename-fullname-and-email.yaml \
  --replay runs/eval-dev-2026-12-20T01-29-25-788Z/08-rename-fullname-and-email \
  --dry-run
```

The project exists only on branch `api-impact-chethan-t`, so `-b api-impact-chethan-t` is
needed. The last command replays saved model answers and shows the gate. Type `approve` there
to see the branch, PR title, body and diff it would push; with `--dry-run` nothing is pushed.

- What it is for, and what it is not for: [`docs/packet/brief.md`](docs/packet/brief.md)
- Rules the code follows: [`CONTRACT.md`](CONTRACT.md) (including amendments A1, `schemaMap`, and A2, post-audit)
- How to run it, every option and status: [`docs/packet/artifact.md`](docs/packet/artifact.md)
- Flow, stop and refusal paths: [`docs/packet/plan.md`](docs/packet/plan.md); the human gate: [`docs/packet/gates.md`](docs/packet/gates.md)
- What ran and what it showed: [`docs/packet/evidence.md`](docs/packet/evidence.md)
- Audit (predictions, the owner's judgments, failed cases, gap account): [`docs/packet/audit-note.md`](docs/packet/audit-note.md)
- What I'd hand to an agent, what I'll keep practicing, and the NARROW decision: [`docs/packet/transfer-reflection.md`](docs/packet/transfer-reflection.md)
- Sign-off (status: SIGNED; the stranger run covered replay + dry-run only): [`SIGN-OFF.md`](SIGN-OFF.md)
- Stranger run (replay + dry-run on a fresh clone, by a tester working alone): [`STRANGER-RUN.md`](STRANGER-RUN.md)
- What Claude did and what stayed mine: [`DRIVERS-SEAT.md`](DRIVERS-SEAT.md)
- Who wrote what, and licenses: [`SOURCES.md`](SOURCES.md)
- Problems met while building it: [`FRICTIONAL.md`](FRICTIONAL.md)
- Target: the SYNTHETIC app in `fixtures/app/` (no real company, user or customer data)

## How the project changed

- **October:** I pitched a tool that shows which frontend code breaks when a backend OpenAPI
  spec changes. Detection only.
- **November:** I moved to third-party vendor API changes (OpenAI functions → tools).
- **Final project:** I returned to my own backend → frontend, and added the fix agent, the human
  gate and a draft pull request. [`docs/packet/brief.md`](docs/packet/brief.md) (2026-12-19)
  replaces the vendor-API version; [`FRICTIONAL.md`](FRICTIONAL.md) records the change.

## Where the agentic parts live

Line numbers are as of the commit that added this table; each one was checked against the file.
The model has no tools of its own: every action below is taken by code.

| Part | Where |
|---|---|
| One run, start to end | `src/run.ts:42` (`runApiImpact`) |
| The loop | `src/agent.ts:224` (`runFixLoop`): first pass over locations `:317`; attempts at one location `:242`; final-check feedback loop `:335` |
| Loop exits, per location | edit applied and no `tsc` error on its line `src/agent.ts:305`; model refused `:269`; refuse-class change, refused without a model call `:318`–`:320`; attempts or run budget used, marked refused `:307`–`:312`. Retries: malformed answer `:257`, blocked citation `:281`, `tsc` error on the edited line `:303` |
| Loop exits, feedback loop | checks pass or budget used `src/agent.ts:335`; no location to feed errors back to `:355`; budget used `:357` |
| Budget | `src/agent.ts:21` (2 attempts per location), `:22` (20 model calls per run); enforced at `:242`, `:243`–`:245`, `:335`, `:357` |
| Tool: model call | `src/model.ts:13` (`claudeCommand`, every tool off), `:28` (live), `:58` (replay); called at `src/agent.ts:248` |
| Tool: spec diff | `src/spec-diff.ts:390` (`diffSpecs`) |
| Tool: scanner | `src/scanner.ts:277` (`scan`) |
| Tool: one-line file edit | `src/agent.ts:288`–`:289` |
| Tool: `tsc` and `bun test` | fixed commands `src/checks.ts:5`–`:6`; per edit `src/agent.ts:296`; final `:329`–`:330` |
| Tool: publish (`gh`, `git`) | `src/gate.ts:173`–`:180` (clone, branch, apply, commit, push, `gh pr create --draft`) |
| Permission policy checks | answer format `src/agent.ts:32`; citation check `:74`–`:110`: one-line `after` `:76`–`:77`, inside the scratch copy and not `node_modules` `:80`–`:90`, not under `testDirs` `:92`, line exists `:97`, `before` matches `:101`, the location asked about `:109`–`:110`; live call confirmed once `src/model.ts:44`; blocked runs cannot be approved `src/gate.ts:62`–`:63`; approve only at an interactive terminal `:84`–`:86`; before publishing: hash recomputed `:143`, empty diff `:147`, base branch `:152`, dry run `:154`; `sandbox-init`: repo must not exist `src/sandbox-init.ts:24`–`:26`, exact `yes` `:49`–`:50` |
| State | `src/state.ts:16` (`RunRecorder`: log `:30`, model exchanges `:37`, JSON `:44`); `state.json` `src/run.ts:151` and `:186`; `diff.patch` `:152`; `approval.json` `src/gate.ts:106` |
| Stop condition | `src/run.ts:112`–`:128` (rescan `:114`, `decideStatus` `:121`, logged `:128`); `src/status.ts:8`–`:17` |
| Gate | `src/gate.ts:67` (`runGate`), `:12` (`renderGate`), `:57` (`diffSha256`); called at `src/run.ts:155`; on approve, diff recomputed `:168` and `publish` `src/gate.ts:129` |

## Toolchain

| Tool | Version used | Needed for |
|---|---|---|
| Bun | 1.4.5 | everything (runtime, `bun test`) |
| TypeScript | 5.9.3 (tool), 7.1.2 (fixture app) | installed by `bun install` |
| ts-morph | 28.0.0 | installed by `bun install` |
| Claude Code (`claude`) | 2.1.353 | live model calls only |
| GitHub CLI (`gh`) | 2.101.0 | `sandbox-init` and approved pull requests only |

Replay mode and `--dry-run` need neither a Claude nor a GitHub login.

## From a fresh clone

```bash
git clone -b api-impact-chethan-t https://github.com/chethangowda-git/info-7375-prompt-engineering-for-generative-ai.git
cd info-7375-prompt-engineering-for-generative-ai/fall-2026/chethan-t/final-project
bun install
(cd fixtures/app && bun install)
bun test                      # 138 tests across 13 files, all offline: model, gh and git calls are recorded, not run
```

### End to end with no logins (replay + --dry-run)

This replays Claude's saved answers from the live dev evaluation for case 08 (two renames in
one schema), runs the real scanner, citation check, `tsc` and `bun test`, and shows the gate. It
makes no model call and no GitHub call.

```bash
bun run api-impact run --repo fixtures/app \
  --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/08-rename-fullname-and-email.yaml \
  --replay runs/eval-dev-2026-12-20T01-29-25-788Z/08-rename-fullname-and-email \
  --dry-run
```

Type `approve` at the gate, in an interactive terminal, to see the branch, PR title, PR body and
diff it would push. Since amendment A2 the gate offers approve only at an interactive terminal:
piped input such as `echo approve | …` gets refuse or defer only, and anything else is recorded
as defer (`runs/replay-dry-run-08/console.txt` shows this). The run writes `runs/<runId>/` (log,
state, diff, approval record). In replay mode the "model calls" count is the number of saved
responses read; nothing is sent. Replay does not check that prompts match the saved ones.

The whole dev evaluation can be replayed the same way (writes a new `runs/eval-dev-<timestamp>/`):

```bash
bun run eval --split dev --replay runs/eval-dev-2026-12-20T09-38-55-934Z
```

### Other commands

```bash
# Live run: shows the exact claude -p command and asks once before the first call.
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/01-rename-user-fullname.yaml [--dry-run] [--keep] [--auto-defer] \
  [--runs-dir <dir>] [--run-id <id>]

# Live evaluation (dev). Held-out is refused unless named; it has been run once and is not rerun.
bun run eval --split dev

# One-time sandbox setup (already done): prints the gh commands and runs them only if you type yes.
bun run sandbox-init

# Controlled failure (R12): SEEDED replays whose citations must be blocked.
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/01-rename-user-fullname.yaml \
  --replay runs/seeded/SEEDED-line-past-end --auto-defer
```

`--run-id` names the run folder (it is not in contract §1). A `blocked` run is one whose `tsc` or
tests fail, or whose checks pass while fix-class locations remain; it can only be refused or
deferred. Details: [`docs/packet/artifact.md`](docs/packet/artifact.md).

The live model command, with every built-in tool and MCP server off (prompt on stdin):

```
claude -p --tools "" --strict-mcp-config --disable-slash-commands --no-session-persistence --output-format text
```

## What ran and what didn't (2026-12-19/20)

Ran (full commands and output in [`docs/packet/evidence.md`](docs/packet/evidence.md)):

- `bun test`: 138 tests across 13 files, all passing, after amendment A2.
- Live dev evaluation, twice: before A2 (`runs/eval-dev-2026-12-20T01-29-25-788Z/`) and after A2
  (`runs/eval-dev-2026-12-20T09-38-55-934Z/`), 11 `claude -p` calls each. Both gave the same
  numbers, and the same prompts, responses and diffs.
- Live held-out evaluation, once, before A2, run by Claude Code at the owner's instruction:
  `runs/eval-held-out-2026-12-20T08-03-59-683Z/` (15 calls). Case 07 is contaminated by
  amendment A1, so results are reported with and without it.

  | | dev: API Impact | dev: grep | held-out: API Impact | held-out: grep | held-out w/o 07: API Impact | held-out w/o 07: grep |
  |---|---|---|---|---|---|---|
  | planted breaks found | 13/13 | 13/13 | 17/17 | 17/17 | 15/15 | 15/15 |
  | false flags | 0/13 | 13/26 | 0/17 | 26/43 | 0/15 | 23/38 |
  | mustNotTouch hits | 0 | 4 | 0 | 11 | 0 | 10 |
  | refusals correct / wrong | 2 / 0 | — | 3 / 0 | — | 3 / 0 | — |
  | fixed within budget | 11/11 | — | 14/14 | — | 12/12 | — |

  The brief's criterion "beats a grep baseline on both found breaks and false flags" was
  **not met**: API Impact and grep tied on found breaks on both splits.
- Failure cases (chosen by the owner): dev 09, 11, 13 and held-out 10, 12, 14. 11 and 12 ended
  `blocked` after correct refusals; the others ended `ready`. See
  [`docs/packet/audit-note.md`](docs/packet/audit-note.md#failed-cases).
- Controlled failure (SEEDED): `runs/SEEDED-controlled-line-past-end/` and
  `runs/SEEDED-controlled-before-mismatch/`. All 8 edits were blocked by the citation check,
  no file changed, the diff was empty and the gate offered only refuse or defer.
- `sandbox-init`, once: the private repo `chethangowda-git/api-impact-sandbox` was created.
- One real pull request, before A2: the owner ran `20261220-081520-6ec4` in their own terminal
  and typed `approve`; draft PR <https://github.com/chethangowda-git/api-impact-sandbox/pull/1>.
  See [`docs/packet/gates.md`](docs/packet/gates.md).
- Replay + `--dry-run` after A2 with piped `approve`: `runs/replay-dry-run-08/` (approve not
  offered; defer recorded).
- The stranger run, 2026-12-20: a tester working alone cloned the branch on their own Mac
  and ran install, `bun test` and replay + `--dry-run` with a typed `approve` (status `ready`,
  `not published (dry-run)`); this is the only typed approve in dry-run since A2. Their
  output was not saved. See [`STRANGER-RUN.md`](STRANGER-RUN.md).
- An independent read-only review: `runs/review/review-2026-12-20T09-21-52Z.md` (25 findings).
- A [Frictional](https://github.com/nikbearbrown/frictional) self-audit with `--run`
  (2026-12-20 EST; 2026-12-21 00:36–00:40 UTC), using [`frictional-run.json`](frictional-run.json) in a clean
  `oven/bun:1.4.5` container. With the committed spec, which turns the network off after
  setup, setup passed and Frictional stopped before the run and the tests: it could not
  confirm the network was off, because Docker Desktop shows extra tunnel interfaces even with no
  network (a Docker Desktop limit). With a copy of the spec that left the network on, setup,
  the replay + `--dry-run` run (status `ready`, `defer` recorded) and `bun test` (138/138)
  passed, after the test path fix in `db9d4643`; before that fix, 2 of 138 tests failed there.
  See [`docs/packet/evidence.md`](docs/packet/evidence.md#frictional-container-run-no-model-call)
  and [`FRICTIONAL.md`](FRICTIONAL.md) entry 12.

Not run:

- A live run, `sandbox-init` or a real pull request from another machine.

## Language note

The final project allows any language, although the course `AGENTS.md` asks for Python; this
tool is TypeScript on Bun, with ts-morph for parsing and `bun test` for tests. Claude is still
the only model provider, called through `claude -p` with all of its tools disabled.
