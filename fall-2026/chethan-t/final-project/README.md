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

- What it is for, and what it is not for: `docs/packet/brief.md`
- Rules the code follows: `CONTRACT.md` (including amendment A1, `schemaMap`)
- Target: the SYNTHETIC app in `fixtures/app/` (no real company, user or customer data)
- Problems met while building it: `FRICTIONAL.md`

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
git clone <course repo URL>
cd info-7375-prompt-engineering-for-generative-ai/fall-2026/chethan-t/final-project
bun install
(cd fixtures/app && bun install)
bun test                      # 129 tests, all offline: model, gh and git calls are recorded, not run
```

### End to end with no logins (replay + --dry-run)

This replays Claude's saved answers from the live dev evaluation for case 08 (two renames in
one schema), runs the real scanner, citation check, `tsc` and `bun test`, shows the gate, and
on approve prints the branch, PR title, PR body and diff it would push. It makes no model call
and no GitHub call.

```bash
echo approve | bun run api-impact run --repo fixtures/app \
  --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/08-rename-fullname-and-email.yaml \
  --replay runs/eval-dev-2026-12-20T01-29-25-788Z/08-rename-fullname-and-email \
  --dry-run
```

Drop `echo approve |` to answer the gate yourself. The run writes `runs/<runId>/` (log, state,
diff, approval record). In replay mode the "model calls" count is the number of saved
responses read; nothing is sent.

The whole dev evaluation can be replayed the same way (writes a new `runs/eval-dev-<timestamp>/`):

```bash
bun run eval --split dev --replay runs/eval-dev-2026-12-20T01-29-25-788Z
```

### Other commands

```bash
# Live run: shows the exact claude -p command and asks once before the first call.
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/01-rename-user-fullname.yaml [--dry-run] [--keep] [--auto-defer]

# Live evaluation (dev). Held-out is refused unless named, and is run once, by the owner.
bun run eval --split dev

# One-time sandbox setup: prints the gh commands and runs them only if you type yes.
bun run sandbox-init

# Controlled failure (R12): SEEDED replays whose citations must be blocked.
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/01-rename-user-fullname.yaml \
  --replay runs/seeded/SEEDED-line-past-end --auto-defer
```

The live model command, with every built-in tool and MCP server off (prompt on stdin):

```
claude -p --tools "" --strict-mcp-config --disable-slash-commands --no-session-persistence --output-format text
```

## What ran and what didn't (2026-12-19/20)

Ran:

- `bun test`: 129 tests across 12 files, all passing.
- Live dev evaluation, once: `runs/eval-dev-2026-12-20T01-29-25-788Z/` (11 `claude -p` calls,
  every prompt and response saved with its date). Results, next to the grep baseline:

  | dev split (7 cases) | API Impact | grep baseline |
  |---|---|---|
  | planted breaks found | 13/13 (100%) | 13/13 (100%) |
  | false flags (of reported locations) | 0/13 (0%) | 13/26 (50%) |
  | mustNotTouch hits | 0 | 4 |
  | refusals correct / wrong | 2 / 0 | — |
  | fixed within budget | 11/11 (100%) | — |

  Replaying those saved responses gives the same numbers.
- Controlled failure: `runs/SEEDED-controlled-line-past-end/` and
  `runs/SEEDED-controlled-before-mismatch/`. All 8 edits were blocked by the citation check,
  no file changed, the diff was empty and the gate offered only refuse or defer.
- Replay + `--dry-run` end to end (the command above).

Not run:

- The held-out evaluation (the owner runs it once).
- `sandbox-init`: the sandbox repo has not been created.
- A real pull request: the publish path (clone, push one branch, `gh pr create --draft`) is
  tested only with a recorder in place of `gh` and `git`.
- A fresh clone from GitHub: this branch has not been pushed.
- The stranger run.

## Language note

The final project allows any language, although the course `AGENTS.md` asks for Python; this
tool is TypeScript on Bun, with ts-morph for parsing and `bun test` for tests. Claude is still
the only model provider, called through `claude -p` with all of its tools disabled.
