# Artifact — API Impact

> Drafted 2026-12-20 by Claude Code from `package.json`, `src/cli.ts`, [`CONTRACT.md`](../../CONTRACT.md)
> and the commands that ran (see [`evidence.md`](evidence.md)). The owner has not yet reviewed
> this draft.

## What it is

A command-line tool, TypeScript on Bun, in `fall-2026/chethan-t/final-project/`. Given an old
and a new OpenAPI spec and a TypeScript frontend, it finds the code the spec change breaks, has
Claude propose a one-line fix for each location, checks every fix in code and with `tsc` and the
frontend's tests, and opens a draft pull request in a sandbox repo only after the owner approves
the exact diff at an interactive terminal. The target used here is the SYNTHETIC app in
`fixtures/app/`.

## Toolchain

| Tool | Version used | Needed for |
|---|---|---|
| Bun | 1.4.5 | runtime and `bun test` |
| TypeScript | 5.9.3 (tool), 7.1.2 (fixture app) | installed by `bun install` |
| ts-morph | 28.0.0 | installed by `bun install` |
| yaml | 2.9.1 | installed by `bun install` |
| Claude Code (`claude`) | 2.1.353 | live model calls only |
| GitHub CLI (`gh`) | 2.101.0 | `sandbox-init` and approved pull requests only |

Replay mode and `--dry-run` need neither a Claude nor a GitHub login. Licenses:
[`SOURCES.md`](../../SOURCES.md).

## Install and test

```bash
cd fall-2026/chethan-t/final-project
bun install
(cd fixtures/app && bun install)
bun test                      # 138 tests across 13 files, offline
bun run typecheck             # tsc --noEmit
```

## Commands

```text
bun run api-impact run --repo <dir> --old-spec <file> --new-spec <file>
                       [--replay <dir>] [--dry-run] [--keep] [--auto-defer]
                       [--runs-dir <dir>] [--run-id <id>]
bun run sandbox-init
bun run eval --split dev|held-out [--replay <dir>]
```

| Option | Meaning |
|---|---|
| `--repo` | the frontend to fix; never modified, all work is in a scratch copy |
| `--old-spec`, `--new-spec` | the two OpenAPI specs; renames must be declared with `x-renamed-from` or `x-enum-renames` |
| `--replay <dir>` | read saved responses `<dir>/model/<n>.json` in order instead of calling the model |
| `--dry-run` | after approval, print branch, PR title, body and diff; no GitHub call |
| `--keep` | keep the scratch copy |
| `--auto-defer` | record `defer` at the gate without asking (used by the evaluation) |
| `--runs-dir <dir>` | where the run folder goes (default `runs/`) |
| `--run-id <id>` | name of the run folder (default `<yyyymmdd-hhmmss>-<4 hex>`); not in contract §1 (review finding L6); used for the SEEDED and replay runs |

### Live run

Shows the exact `claude -p` command and asks once, before the first call; it runs only if you
type `yes`.

```bash
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/08-rename-fullname-and-email.yaml
```

The model command, with every built-in tool and MCP server off and the prompt on stdin:

```text
claude -p --tools "" --strict-mcp-config --disable-slash-commands --no-session-persistence --output-format text
```

### No logins: replay + dry-run

Replays the saved live answers for dev case 08 and runs the real scanner, citation check, `tsc`
and `bun test`, then shows the gate:

```bash
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/08-rename-fullname-and-email.yaml \
  --replay runs/eval-dev-2026-12-20T01-29-25-788Z/08-rename-fullname-and-email \
  --dry-run
```

Type `approve` at the gate in an interactive terminal to see what would be pushed. Since
amendment A2, approve is offered only at an interactive terminal: piped input
(`echo approve | …`) is offered refuse or defer only, and anything else is recorded as defer.
`runs/replay-dry-run-08/console.txt` shows that case.

### Evaluation

```bash
bun run eval --split dev                                               # live, asks once
bun run eval --split dev --replay runs/eval-dev-2026-12-20T09-38-55-934Z   # no model call
```

Each case runs with `--auto-defer`; the answer key is read after all runs; output goes to
`runs/eval-<split>-<timestamp>/` (`summary.md`, `summary.json`, one folder per case, the grep
baseline). Held-out is refused unless `--split held-out` is named. It has been run once and must
not be run again.

### Controlled failure (SEEDED)

```bash
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/01-rename-user-fullname.yaml \
  --replay runs/seeded/SEEDED-line-past-end --auto-defer
```

### Sandbox setup (one time, already done)

`bun run sandbox-init` checks that `chethangowda-git/api-impact-sandbox` does not exist, prints
the `gh` commands, and runs them only on an exact `yes`. It was run once on 2026-12-20.

## What a run writes

`runs/<runId>/`: `log.txt`, `state.json` (changes, locations, attempts, outcomes,
`refusedChanges`, budget, checks, status, diff hash, decision), `model/<n>.json`, `diff.patch`,
`approval.json`. Home paths are written as `~`.

## Statuses

| Status | Meaning | Gate |
|---|---|---|
| `ready` | rescan finds no fix-class location left, nothing refused, `tsc` and tests pass | approve, refuse, defer |
| `partial` | checks pass, no unaccounted fix location, but something was refused, including a refuse-class change with no location (A2) | approve, refuse, defer |
| `blocked` | `tsc` or tests fail, **or** checks pass but fix-class locations remain unaccounted for (review finding L2) | refuse, defer |

## Limits

- TypeScript frontends only; tested only on the SYNTHETIC app.
- Passing `tsc` and the tests is not proof that behavior is unchanged.
- Budgets are fixed: 2 attempts per location, 20 model calls per run.
- Known limits from the review (M3, M6, M8, M10, L3, L5) are listed in
  [`audit-note.md`](audit-note.md).
