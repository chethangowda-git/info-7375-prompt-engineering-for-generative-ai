# CONTRACT — API Impact

> Written 2026-12-19, before any API Impact code exists. Drafted with Claude from my answers in a claude.ai chat;
> see SOURCES.md. Tests in `tests/` are written from this file before
> implementation. Every numbered rule must have at least one test.

## 1. Command line

```
bun run api-impact run --repo <dir> --old-spec <file> --new-spec <file>
                       [--replay <dir>] [--dry-run] [--keep] [--auto-defer]
bun run sandbox-init
bun run eval --split dev|held-out [--replay <dir>]
```

- `--repo`: the frontend to fix. Never modified; all work happens in a scratch copy.
- `--replay <dir>`: use saved model responses from `<dir>` instead of calling the model.
- `--dry-run`: after approval, print what would be pushed; make no GitHub call.
- `--keep`: keep the scratch copy after the run.
- `--auto-defer`: the gate records `defer` without asking (used only by the evaluation).
- `eval --split held-out` is refused unless `--split held-out` is passed explicitly.

## 2. Target configuration

The target repo is described by `api-impact.config.json` at its root:

```json
{
  "typesFile": "src/api/types.ts",
  "sourceDirs": ["src"],
  "testDirs": ["tests"],
  "sandboxRepo": "chethangowda-git/api-impact-sandbox",
  "baseBranch": "main"
}
```

Schemas map to TypeScript interfaces of the same name in `typesFile` (`User` ↔ `User`).
Files under `testDirs` are never flagged and never edited.

## 3. Spec diff (code, no model)

R3.1 The diff compares old and new specs and emits one change record per difference, each with
an id, a kind, the old and new names, and a class (`fix`, `refuse` or `ignore`):

| Kind | How it is detected | Class |
|---|---|---|
| property-renamed | new property has `x-renamed-from: <old>` | fix |
| path-renamed | new path item has `x-renamed-from: <old path>` | fix |
| parameter-renamed | new parameter has `x-renamed-from: <old name>` | fix |
| enum-value-renamed | enum has `x-enum-renames: {new: old}` | fix |
| property-removed | old property missing in new spec, no marker | refuse |
| type-changed | same property, different `type` or `format` | refuse |
| property-added-optional | new property not in `required` | ignore |
| anything else | — | refuse |

R3.2 Example values in the spec never produce change records.

## 4. Scanner (code, no model)

R4.1 Uses ts-morph with the target's `tsconfig.json`, so it resolves types, not just names.

R4.2 For each `fix` or `refuse` change it reports every location in `sourceDirs`, as
`{changeId, file, line, text}`, where:
- property changes: the interface member in `typesFile`, every property access whose symbol is
  that member, and every object-literal key (including shorthand) contextually typed by that
  interface;
- path changes: every string or template literal whose shape matches the old path template;
- parameter changes: every string or template literal containing `?<old>=` or `&<old>=`;
- enum changes: the old value in the type alias, as a `Record` key, and every string literal
  whose contextual type is that enum.

R4.3 It must never report comments, identifiers that only share a name with a changed field
(another interface's member, a local variable or parameter, a mapper's own output type, `Error.message`),
or anything in `testDirs`.

R4.4 Output order is stable: by file, then line.

## 5. Fix agent loop

R5.1 `refuse`-class locations are marked refused by code without calling the model.

R5.2 For each `fix`-class location, in scanner order, the tool sends one prompt containing: the
change record, the current file path, the current text of the cited line with its current line
number, up to 5 lines around it, and any `tsc` or test errors from the previous attempt for that
file. Never the answer key, never credentials.

R5.3 The model must answer with JSON only, one of:
```json
{"action":"edit","file":"src/lib/mappers.ts","line":35,"before":"<exact current line>","after":"<new line>"}
{"action":"refuse","reason":"<why>"}
```
Anything else counts as a failed attempt.

R5.4 Citation check (code, before any edit). The edit is applied only if all hold:
1. `file` is inside the scratch copy and not under `testDirs`;
2. `line` exists in the file as it is now;
3. `before` equals that line exactly;
4. the location is a scanner-confirmed location, with line numbers kept current after earlier
   edits (one-line edits never change line counts; if a count changes, the scanner reruns).
A failed check blocks the edit, is logged, and counts as an attempt.

R5.5 After each applied edit, run `tsc --noEmit` in the scratch copy. After all locations, run
`tsc --noEmit` and `bun test`. On failure, errors are fed back (R5.2) to locations in the
failing files while budget remains.

R5.6 Budget: at most 2 attempts per location and 20 model calls per run. When either runs out,
unfinished locations are marked refused.

R5.7 The model never runs commands, edits files, or ends the run.

## 6. Stop condition (code decides)

R6.1 The run is `ready` only when the scanner, rerun on the scratch copy against the new spec,
reports zero remaining `fix`-class locations, and `tsc --noEmit` and `bun test` both pass.

R6.2 Otherwise the run is `blocked` (checks failing) or `partial` (some refused). A `blocked`
run may reach the gate for refuse or defer only, never approve.

## 7. Human gate

R7.1 The gate shows once per run: the change records, every location with its outcome (fixed,
refused with reason, blocked citation), check results, and the full unified diff.

R7.2 It computes the SHA-256 of the exact diff shown and asks: approve, refuse or defer.

R7.3 Every decision is written to `runs/<runId>/approval.json` with decision, diff SHA-256,
timestamp and approver `owner`.

R7.4 On approve: recompute the diff hash; if it differs from the approved hash, stop with no
GitHub call. If it matches: with `--dry-run`, print the branch name, PR title, PR body and diff
and stop; otherwise create branch `api-impact/<runId>` from `baseBranch` in a fresh clone of
`sandboxRepo`, apply the diff, commit, push that branch only, and open a **draft** PR with
`gh pr create --draft --repo <sandboxRepo>`.

R7.5 Refuse discards the scratch copy. Defer stops and keeps the run log.

## 8. Model calls

R8.1 Live calls go through `claude -p` with all of Claude Code's tools disabled. The exact
command is shown to the owner and confirmed before first use.

R8.2 Every prompt and response is saved to `runs/<runId>/model/<n>.json` with its date.

R8.3 `--replay <dir>` reads saved responses in order and makes no model call. If a needed
response is missing, the run stops.

## 9. State and logs

R9.1 Each run writes `runs/<runId>/state.json` (changes, locations, attempts, outcomes, budget
used) and `runs/<runId>/log.txt`. Paths under the user's home are written as `~`.

## 10. Sandbox setup

R10.1 `sandbox-init` prints the exact `gh` commands to create **private** repo
`chethangowda-git/api-impact-sandbox` and push `fixtures/app/` as its first commit on `main`,
and runs them only after the owner types `yes`. It refuses if the repo already exists.

## 11. Evaluation

R11.1 For each case in the chosen split: run API Impact with the case's spec on a scratch copy
of `fixtures/app/` using `--auto-defer`, then score against that split's `answer-key.json`:
- found: answer-key locations the scanner reported (match on file and line in the base files);
- false flags: reported locations not in the answer key (each `mustNotTouch` hit is listed by name);
- refusals: correct (expected `refuse`) or wrong;
- fixed within budget: share of non-refused `fix` locations with a `ready` run.

R11.5 Answer-key format (`eval/<split>/answer-key.json`):
```json
{"split":"dev","cases":[{"case":"01-…","spec":"01-….yaml","description":"…","expected":"fix|refuse|no-change",
  "locations":[{"file":"src/…","line":9,"text":"…","outcome":"fix|refuse","referenceFix":"…|null"}],
  "mustNotTouch":[{"file":"src/…","line":6,"text":"…"}]}]}
```
`referenceFix` is informational; a fix is correct when the run is `ready` (R6.1).

R11.2 A grep baseline scores the same way: for each change, `grep -n -w` the old name (or old
path segment) across `sourceDirs`.

R11.3 The answer key is read only by the scorer, after the run, and never passed to the agent.

R11.4 Raw output is saved under `runs/eval-<split>-<timestamp>/`. Held-out is run once, by the
owner.

## 12. Controlled failure

R12.1 Two SEEDED replay responses in `runs/seeded/`: one citing a line past the end of
`src/lib/mappers.ts`, one whose `before` text doesn't match the cited line. Running each must
show the edit blocked by R5.4, no file changed, and no gate approval possible for that location.

Amendment A1 (2026-12-19): §2 gains an optional schemaMap, because the fixture's Error schema is implemented as ApiErrorBody. Found from the held-out file name and the contract during part 4; no held-out spec or answer key was opened.

Amendment A2 (post-audit, 2026-12-20): fixes for findings of the independent review
(`runs/review/review-2026-12-20T09-21-52Z.md`), judged genuine by the owner in
`docs/packet/audit-note.md`. Tests: `tests/a02-post-audit.test.ts`.
- H2: R5.3/R5.4: the `after` text must be one line. A multi-line `after` fails the citation
  check, is logged as a blocked citation and counts as an attempt. Line counts therefore never
  change and line drift is impossible by construction (M9). `tests/r05-fix-loop.test.ts`'s
  drift test was edited once, with the owner's approval, to prove this.
- H3: R6.2: any `refuse`-class change makes the run at best `partial` and is shown at the gate,
  even when the scanner reports no location for it; `state.json` lists it under `refusedChanges`.
- H5: R5.6: a refusal on a retry of a location that is already fixed is recorded on that
  location's outcome (`refusalAfterFix`) and shown at the gate.
- M5: R7.2: approve requires an interactive terminal. When the answer comes from a
  non-interactive stdin, the gate offers only refuse or defer and never records approve.
  Tests inject the answer.
- M11: R9.1: run logs name the model source; live runs say `live`, including evaluation runs.
