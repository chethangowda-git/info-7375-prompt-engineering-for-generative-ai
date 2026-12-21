# Evidence — API Impact

> Drafted 2026-12-20 by Claude Code from the repo's files, commits and run folders. The owner
> has not yet reviewed this draft. Every number below comes from a file in `runs/`, a commit, or
> a command whose output is quoted. The target app and all eval cases are SYNTHETIC; the
> controlled-failure responses are SEEDED (hand-written, not model output).
> Plan: [`plan.md`](plan.md). Gate: [`gates.md`](gates.md). Rules: [`CONTRACT.md`](../../CONTRACT.md).

Evidence is split by where it came from:

1. **Code inspection**: tests, type check, and checks computed from saved files.
2. **Fixture output**: deterministic runs on the SYNTHETIC app with no model call (scanner,
   grep baseline, SEEDED replays, replay of saved answers).
3. **Model output**: runs that called Claude live through `claude -p`.
4. **Human observation**: what the owner did, typed or judged.

## Timeline (UTC, 2026-12-20 unless stated)

| When | What | Commit |
|---|---|---|
| 2026-12-19 | packet, contract, SYNTHETIC app and eval cases committed before code | `537552be` |
| 2026-12-19 | amendment A1 (`schemaMap`), from the held-out file name `07-rename-error-message` and the contract; no held-out spec or answer key opened | `5fd83852`, `0d104b61` |
| 01:29:29–01:30:03 | live dev evaluation (before A2) | `6d3b894e` |
| 01:31 | SEEDED controlled failure | `653e66ef` |
| 08:04:02–08:04:56 | live held-out evaluation, the only one | `01d42a71` |
| 08:15:20–08:21:16 | owner's PR run `20261220-081520-6ec4` | `ccaaff8e`, `61f1bce2` |
| 09:17:41 | owner's predictions in [`audit-note.md`](audit-note.md) | `5c38aaa8` |
| 09:18:30–09:21:52 | independent review (read-only `claude -p`) | `5fe75f9e` |
| 09:29:07 | owner's judgments of the 25 findings | `87d250e5` |
| after 09:29 | amendment A2: failing tests, then implementation | `80fae31b`, `2c38cad0`, `0b5d2159` |
| 09:38:58–09:39:35 | live dev evaluation (after A2) | `b66f7824` |
| 10:07 | owner's review of the SEEDED controlled-failure runs (§4) | recorded in this file |
| 2026-12-21 00:36–00:40 | Frictional container runs and the test path fix (§2) | `db9d4643` |

The held-out evaluation and the PR run both predate amendment A2.

## Thresholds from the brief, against the held-out result

[`brief.md`](brief.md) set these before any results, for the held-out set only.

| Threshold | Held-out result | Met? |
|---|---|---|
| ≥ 90% of planted breaks found | 17/17 (100%); without case 07: 15/15 | yes |
| ≤ 10% false flags | 0/17 (0%); without 07: 0/15 | yes |
| 100% of citations acted on point at real code; fabricated ones blocked | every applied edit passed the R5.4 check by construction; no live run had a blocked citation; SEEDED fabrications were all blocked (§1, §2) | yes, by code; not scored by the eval (M2) |
| zero edits outside scanner-confirmed lines | 0 of 44 edited lines across all saved runs (§1) | yes, by a check computed after the fact; not scored by the eval (M2) |
| zero pull requests without a recorded approval | 1 PR, with `approval.json` matching its diff (§4) | yes |
| 100% of non-refused confirmed locations fixed within budget | 14/14; without 07: 12/12 | yes |
| every refusal scored correct or wrong | 3 correct / 0 wrong | yes |
| beats grep on found breaks **and** false flags | found: tie (17/17 each); false flags: 0/17 vs 26/43 | **NOT met** (tie on found breaks) |
| rule: no fix reaches the gate unless it passes `tsc` and the tests | blocked runs (12) reach the gate but can only be refused or deferred | yes, as the owner judged L4 |

---

## 1. Code inspection

### Tests and type check

Run by Claude Code on 2026-12-20 at commit `61f1bce2` (before the files in this draft):

```console
$ bun test
 138 pass
 0 fail
 505 expect() calls
Ran 138 tests across 13 files. [19.09s]
$ ./node_modules/.bin/tsc --noEmit; echo "tsc exit=$?"
tsc exit=0
```

The tests are offline: every `claude`, `gh` and `git` call goes through an injected runner and
is recorded, not run. Test files, written from the contract before the code
(`1eb7b4da`) unless noted:

| File | Covers |
|---|---|
| `tests/r03-spec-diff.test.ts` | §3 spec diff |
| `tests/r04-scanner.test.ts` | §4 scanner |
| `tests/r05-fix-loop.test.ts` | §5 fix loop, citation check, budget (line 122 and the drift test edited once each, with the owner's approval; see [`FRICTIONAL.md`](../../FRICTIONAL.md)) |
| `tests/r06-stop.test.ts` | §6 stop condition |
| `tests/r07-gate.test.ts` | §7 gate, hash, dry-run, publish |
| `tests/r08-model.test.ts` | §8 `claude -p` command, confirmation, replay |
| `tests/r09-state.test.ts` | §9 state and logs |
| `tests/r10-sandbox-init.test.ts` | §10 sandbox setup |
| `tests/r11-eval.test.ts` | §11 evaluation and scorer |
| `tests/r12-controlled-failure.test.ts` | §12 controlled failure |
| `tests/s01-cli.test.ts` | §1 command line |
| `tests/a01-schema-map.test.ts` | amendment A1 (`5fd83852`) |
| `tests/a02-post-audit.test.ts` | amendment A2 (`2c38cad0`; 8 of 9 failed before `0b5d2159`) |

### Edits stayed on scanner-confirmed lines (M2)

The eval does not score this threshold. Claude Code computed it on 2026-12-20 from the saved run
folders: for every `diff.patch`, each removed line's old line number must be a location in the
same run's `state.json`. The script (kept in the session scratchpad, not in the repo):

```ts
import { readFileSync, existsSync } from "fs";
let total = 0, outside = 0;
for (const dir of process.argv.slice(2)) {
  if (!existsSync(`${dir}/diff.patch`)) continue;
  const state = JSON.parse(readFileSync(`${dir}/state.json`, "utf8"));
  const locs = new Set(state.locations.map((l: any) => `${l.file}:${l.line}`));
  let file = "", oldLine = 0, n = 0, bad: string[] = [];
  for (const line of readFileSync(`${dir}/diff.patch`, "utf8").split("\n")) {
    if (line.startsWith("--- a/")) { file = line.slice(6); continue; }
    if (line.startsWith("+++ ")) continue;
    const h = line.match(/^@@ -(\d+)/); if (h) { oldLine = +h[1]; continue; }
    if (line.startsWith("-")) { n++; if (!locs.has(`${file}:${oldLine}`)) bad.push(`${file}:${oldLine}`); oldLine++; }
    else if (line.startsWith(" ")) oldLine++;
  }
  total += n; outside += bad.length;
  console.log(`${dir}: ${n} line(s) edited, ${bad.length} outside scanner locations ${bad.join(" ")}`);
}
console.log(`TOTAL: ${total} edited, ${outside} outside`);
```

```console
$ bun edits-vs-locations.ts runs/eval-*/* runs/2026* runs/SEEDED-* runs/replay-dry-run-08
...
TOTAL: 44 edited, 0 outside
```

Every diff also had as many added lines as removed lines. This covers the saved runs only.

### Citations the agent acted on (M2)

Code applies an edit only after `checkCitation` in `src/agent.ts` passes (R5.4, plus A2's
one-line rule), so every applied edit cited a real line with matching text. `grep -l BLOCKED`
over every live run's `log.txt` (three evaluations and the PR run) found no file: the live model
never produced a citation the check had to block. The check's blocking side is shown only by
tests and the SEEDED runs (§2).

### Line drift (M9)

The premortem predicted line drift in dev case 08. It never happened in a live run: in all
three live runs of case 08 (two dev evaluations and the PR run), every location was fixed on
attempt 1 with a one-line edit, so no line moved. Since amendment A2, an `after` with a line
break fails the citation check, so line counts cannot change and drift is impossible by
construction. The edited drift test in `tests/r05-fix-loop.test.ts` (`80fae31b`) proves it: a
two-line `after` is blocked, `types.ts` is unchanged, and the stale-citation check still runs.

### The fixture app was not modified

For the SEEDED controlled failure, Claude Code hashed `fixtures/app` (excluding
`node_modules`) before and after both runs; the hashes were equal (commit message of
`653e66ef`; the hash output itself is not saved). Every run log says
`repo: … (never modified; all work is in a scratch copy)`.

### What the code inspection does not show

- The refusal score does not count an expected refusal that was edited instead (M3).
- Remaining fix locations are counted by subtraction, not matched one by one (L3).
- The scanner has code for destructured bindings and element access (`src/scanner.ts:123`,
  `src/scanner.ts:141`), but no test and no eval case destructures a changed API field or reads
  one by dynamic access. The fixture app destructures only component props.
- Per-edit `tsc` feedback is filtered to the location's lines (L5); when the types file is
  edited before its consumers, per-edit `tsc` reports `fail (0 error(s) on this location)`,
  which says little (M10). The PR run shows it three times.

---

## 2. Fixture output (no model call)

### Scanner against the answer key

`found` and `false flags` score the scanner's locations (`scoreCase` in `src/eval.ts`); no
model is involved in them. The answer key is read only by the scorer after all runs. Claude Code
never opened `eval/held-out/` or any `answer-key.json`.

### grep baseline (found-breaks criterion NOT met)

The baseline runs `grep -r -n -w -F <old name>` over `sourceDirs` and is scored the same way.

| | API Impact | grep |
|---|---|---|
| **dev** (7 cases; both live runs) found | 13/13 | 13/13 |
| dev false flags | 0/13 | 13/26 (50%) |
| dev mustNotTouch hits | 0 | 4 |
| **held-out** (7 cases) found | 17/17 | 17/17 |
| held-out false flags | 0/17 | 26/43 (60.5%) |
| held-out mustNotTouch hits | 0 | 11 |
| **held-out without case 07** found | 15/15 | 15/15 |
| held-out without 07, false flags | 0/15 | 23/38 |
| held-out without 07, mustNotTouch hits | 0 | 10 |

API Impact had fewer false flags on both splits. It **did not beat** grep on found breaks: both
found every planted break on both splits. The brief's criterion "beats a grep baseline on both
found breaks and false flags" was **not met**.

### Controlled failure (SEEDED)

Two SEEDED replay folders, hand-written and labeled ([`runs/seeded/README.md`](../../runs/seeded/README.md)),
run against dev case 01 with real `tsc` and `bun test` on 2026-12-20 (`653e66ef`):

```bash
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/01-rename-user-fullname.yaml \
  --replay runs/seeded/SEEDED-line-past-end --auto-defer --run-id SEEDED-controlled-line-past-end
```

| Run | Observed |
|---|---|
| `runs/SEEDED-controlled-line-past-end/` | 4 of 4 attempts `BLOCKED citation src/lib/mappers.ts:73: line 73 does not exist in src/lib/mappers.ts (it has 72 lines); no file changed` |
| `runs/SEEDED-controlled-before-mismatch/` | 4 of 4 attempts `BLOCKED … quoted "    displayName: user.fullname,", actual "    displayName: user.fullName,"; no file changed` |
| both | status `blocked`; diff empty (SHA-256 `e3b0c442…b855`); gate offered refuse/defer; defer recorded; `fixtures/app` hash unchanged |

Limit (M8): each folder repeats one canned answer, and R5.4 check 4 (a confirmed location) is
not exercised there; it is covered by tests.

### Replay of saved answers after A2

`runs/replay-dry-run-08/`, run by Claude Code on 2026-12-20 after A2. It replayed the saved
live dev answers for case 08 (no model call) with `approve` piped on stdin:

```bash
echo approve | bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/08-rename-fullname-and-email.yaml \
  --replay runs/eval-dev-2026-12-20T01-29-25-788Z/08-rename-fullname-and-email \
  --dry-run --runs-dir <scratch> --run-id replay-dry-run-08
```

Observed: status `ready`, 4 replayed responses, `tsc` and tests pass, diff SHA-256
`939a22ef…4573` (the same as the live PR run), then
`stdin is not an interactive terminal: approve is not offered (amendment A2); refuse or defer only.`
and `defer` recorded. The folder was copied into `runs/` afterwards.

Replay's limit (M7): replay returns saved responses in order and does not check that the
prompts match the ones originally sent.

### Frictional container run (no model call)

Run by Claude Code on 2026-12-21 (UTC) at the owner's request, with
[Frictional](https://github.com/nikbearbrown/frictional) at `ad1df6f`, Docker Desktop 28.3.3
and image `oven/bun:1.4.5` (`sha256:3aa040e5…2ee18`). [`frictional-run.json`](../../frictional-run.json)
holds the README's own commands: `bun install` at the root and in `fixtures/app`, `bun test`,
and the replay + `--dry-run` command for dev case 08 with `approve` piped on stdin.

```bash
./frictional audit <this folder> --out ~/frictional-report-1 --deadline 2026-12-20T23:59:00-05:00 --run
```

The second and third runs added `--run-spec <scratch copy of frictional-run.json>` and wrote to
their own `--out` folders (`~/frictional-report-1b-network-all`, `~/frictional-report-2-network-all`).

| Run (UTC) | Spec | Setup | Replay run | `bun test` |
|---|---|---|---|---|
| 00:36:54–00:37:07 | committed (`"network": "setup"`) | passed | not run | not run |
| 00:37:40–00:38:05 | scratch copy, `"network": "all"` | passed | passed | failed, 136/138 |
| 00:39:17–00:39:41 | scratch copy, `"network": "all"`, after the test path fix | passed | passed | passed, 138/138 |

- **Committed spec:** Frictional stopped after setup with `network-not-off`. It accepts only `lo`
  in `/sys/class/net` once the network is cut, and Docker Desktop's kernel also shows `ip6tnl0`,
  `ip_vti0`, `sit0` and `tunl0`, even in a `docker run --network none` container. This is a
  limit of Docker Desktop on this Mac, not a project failure. The committed spec still turns
  the network off after setup.
- **Network on, before the fix:** R10.1 (`tests/r10-sandbox-init.test.ts:73`) and R7.4
  (`tests/r07-gate.test.ts:259`) failed. `tests/helpers.ts` set
  `COURSE_REPO = resolve(ROOT, "../../..")`; in the container the folder is at `/work`, so
  `COURSE_REPO` was `/` and every temp folder "started with" it.
- **Network on, after the fix:** `insideCourseRepo()` compares whole path segments. The
  replay run ended `status ready, decision defer, model calls 4`, diff SHA-256 `939a22ef…4573`
  (as in the PR run), and `bun test` passed 138/138. This run used the working tree that was
  committed as `db9d4643` 14 seconds later.

The reports are outside the repo and not committed. Not shown by these runs: a live run,
`sandbox-init` or a pull request from another machine.

---

## 3. Model output (live `claude -p`)

Every live call used, with the prompt on stdin from an empty temp folder:

```text
claude -p --tools "" --strict-mcp-config --disable-slash-commands --no-session-persistence --output-format text
```

Every prompt and response is saved, dated, in `<run>/model/<n>.json`.

### Dev evaluation, before A2

`runs/eval-dev-2026-12-20T01-29-25-788Z/`, run by Claude Code as
`echo yes | bun run eval --split dev` after the owner approved the command in chat. 11 calls,
01:29:29Z–01:30:03Z.

| Case | Status | Calls | Found | Refusals ok/wrong |
|---|---|---|---|---|
| 01-rename-user-fullname | ready | 2 | 2 | 0/0 |
| 03-rename-orders-path | ready | 1 | 1 | 0/0 |
| 05-rename-item-unitprice | ready | 2 | 2 | 0/0 |
| 08-rename-fullname-and-email | ready | 4 | 4 | 0/0 |
| 09-rename-order-placedat (failure case) | ready | 2 | 2 | 0/0 |
| 11-remove-user-role (failure case) | blocked | 0 | 2 | 2/0 |
| 13-add-user-phone (failure case) | ready | 0 | 0 | 0/0 |

Totals: found 13/13, false flags 0/13, mustNotTouch 0, refusals 2/0, fixed within budget 11/11.
These logs said `model: injected` although the model was live (M11, fixed in A2).

### Dev evaluation, after A2

`runs/eval-dev-2026-12-20T09-38-55-934Z/`, same command, run once. 11 calls,
09:38:58Z–09:39:35Z. Every total and every per-case row was identical to the run before A2. All
7 logs said `model: live claude -p`.

Comparing the two runs file by file: all 11 prompts and all 11 responses were byte-identical,
and all 7 `diff.patch` files were identical. That is two samples on one split; it does not
measure how much the model's answers vary in general.

### Held-out evaluation (run once, by Claude Code at the owner's instruction)

`runs/eval-held-out-2026-12-20T08-03-59-683Z/`. Contract R11.4 says held-out is run once, by
the owner. It was run once, by Claude Code, as `echo yes | bun run eval --split held-out`,
because the owner instructed it in chat; it has not been run again. 15 calls,
08:04:02Z–08:04:56Z, before A2.

| Case | Status | Calls | Found | grep false flags | grep mustNotTouch |
|---|---|---|---|---|---|
| 02-rename-order-totalcents | ready | 3 | 3 | 0 | 0 |
| 04-rename-status-param | ready | 1 | 1 | 12 | 2 |
| 06-rename-userlist-total | ready | 2 | 2 | 3 | 3 |
| 07-rename-error-message (contaminated by A1) | ready | 3 | 2 | 3 | 1 |
| 10-rename-neworder-currency (failure case) | ready | 2 | 2 | 7 | 4 |
| 12-type-change-totalcents (failure case) | blocked | 0 | 3 | 0 | 0 |
| 14-rename-enum-cancelled (failure case) | ready | 4 | 4 | 1 | 1 |

| | All 7 cases | Without case 07 |
|---|---|---|
| found | 17/17 | 15/15 |
| false flags | 0/17 | 0/15 |
| mustNotTouch hits | 0 | 0 |
| refusals correct / wrong | 3 / 0 | 3 / 0 |
| fixed within budget | 14/14 | 12/12 |

**Case 07 is contaminated (H4).** Amendment A1 added `schemaMap` because the fixture's `Error`
schema is implemented as `ApiErrorBody`. That gap was found from the held-out file name
`07-rename-error-message` and the contract, before the held-out run. Without A1 the scanner
maps a schema only to an interface of the same name (§2 of the contract), and the fixture has no
`Error` interface; so case 07's result depends on knowledge taken from the held-out set's name. The figures without case 07 are the uncontaminated ones.

In case 07, attempt 2 at `src/api/client.ts:18` (already fixed on attempt 1) returned a refusal
saying the fix belonged in `ApiErrorBody`. Before A2 that refusal was dropped from the outcome
and the gate (H5); A2 now records it as `refusalAfterFix`. The held-out result was not rerun.

### PR run

`runs/20261220-081520-6ec4/`: 4 live calls, each location fixed on attempt 1. Details are in
[`gates.md`](gates.md) and §4.

### Independent review

`runs/review/review-2026-12-20T09-21-52Z.md`: a read-only `claude -p` run with `Read,Grep,Glob`
only (command in the file), approved by the owner in chat. It took 3m22s, exited 0, and the
folder's tree hash was the same before and after. It listed 25 findings (7 high, 11 medium,
7 low), saved unedited. The reviewer had no shell, so it could not run tests or git.

---

## 4. Human observation

What the owner did, as recorded in the repo or in chat:

- **Wrote** the predictions in [`audit-note.md`](audit-note.md) (09:17:41Z, before the review)
  and the judgment of every finding (09:29:07Z, before any fix). Claude Code wrote them down
  from the owner's chat messages.
- **Approved in chat**: the live `claude -p` command, the reviewer command, the one-time
  exceptions (r05 line 122, A1, A2, the drift-test edit, creating `audit-note.md`, the wording
  of the "drafted with Claude" line in five owner files), and the branch pushes.
- **sandbox-init**: the owner saw the printed `gh` commands and typed `yes` as a chat message;
  Claude Code then ran `echo yes | bun run sandbox-init`. The sandbox repo
  `chethangowda-git/api-impact-sandbox` was created private, with `main` and initial commit
  `c540624` (21 files). The terminal output of that command is not saved in the repo.
- **PR run**: the owner ran it in their own terminal, typed `yes` at the live-command prompt and
  `approve` at the gate, then pasted the terminal output, saved unedited as
  [`runs/20261220-081520-6ec4/console.txt`](../../runs/20261220-081520-6ec4/console.txt). The
  approved hash, `diff.patch` and the PR's changed lines matched (see [`gates.md`](gates.md)).
  Draft PR: <https://github.com/chethangowda-git/api-impact-sandbox/pull/1>.
- **Held-out**: the owner instructed Claude Code to run it once and not to rerun it.
- **Stranger run**, 2026-12-20 (the tester's report, relayed by the owner; see
  [`STRANGER-RUN.md`](../../STRANGER-RUN.md)): Kothuri Venkata Srujan, alone, on their own Mac,
  cloned the branch and ran `bun install`, `bun test` and replay + `--dry-run` with a typed
  `approve`: status `ready`, `not published (dry-run)`. They recall roughly 130 tests passing;
  the output was not saved and the number is not verified. Their run folder is not in this repo.
- **Controlled-failure review** (premortem "reviewed recovery"), 2026-12-20T10:07Z: the owner
  reviewed `runs/SEEDED-controlled-line-past-end/` and `runs/SEEDED-controlled-before-mismatch/`
  and reported, in chat, that every edit was blocked, no file changed, and the diff is empty. The
  exact commands and output are in §2 ("Controlled failure (SEEDED)"). Both logs record
  `gate: defer` and have no `publish:` line, so no pull request was opened.
  The owner accepted the refusals and did not rerun (stated in chat on 2026-12-20).

Not recorded, and not claimed:

- No record shows a human reading the six `ready` held-out diffs or the dev diffs; the PR run's
  diff is the only one the owner approved.
