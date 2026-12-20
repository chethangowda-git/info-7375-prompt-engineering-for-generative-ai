# Gates — API Impact

> Drafted 2026-12-20 by Claude Code from `src/gate.ts`, `src/run.ts`, [`CONTRACT.md`](../../CONTRACT.md)
> §7 and amendment A2, and the run folder `runs/20261220-081520-6ec4/`. The owner has not yet
> reviewed this draft.

## The one human gate

API Impact has one human gate per run, after the code has decided the run's status and before
anything leaves the machine. The owner (Chethan Gowda GT) is the only approver.

The gate shows, once (R7.1):

1. the run id and status (`ready`, `partial` or `blocked`);
2. every change record from the spec diff, with its class (`fix`, `refuse`, `ignore`);
3. every scanned location with its outcome (FIXED or REFUSED, with the reason), the number of
   attempts and each `blocked citation` with its reason; after A2, also a `refused after fix`
   note (H5) and a list of refused changes that had no scanned location (H3);
4. the results of `tsc --noEmit` and `bun test`;
5. the full unified diff and its SHA-256.

It then asks one question, naming the run and the hash:
`Decision for run <runId> (diff SHA-256 <hash>) [approve/refuse/defer]:`

## What an approval is bound to

The decision is written to `runs/<runId>/approval.json` as
`{decision, diffSha256, timestamp, approver: "owner"}` (R7.3). The hash is the SHA-256 of the
exact diff text printed above the question; the same text is saved as `diff.patch`.

On approve, the code recomputes the diff from the scratch copy and its hash. If the hash differs
from the approved one, it prints `STOP: …` and makes no GitHub call (R7.4). Only when the hashes
match does it either print the would-be PR (`--dry-run`) or open a draft PR in the sandbox repo.

Choices by status and terminal:

| Situation | Choices offered | Source |
|---|---|---|
| status `blocked` | refuse, defer | `gateOptions` in `src/gate.ts` (R6.2) |
| status `ready` or `partial`, interactive terminal | approve, refuse, defer | same |
| stdin is not an interactive terminal | refuse, defer; one try; anything else is recorded as defer | A2/M5, `runGate` |
| `--auto-defer` (evaluation only) | none asked; defer recorded | §1 |

## Example: the PR run `20261220-081520-6ec4`

The owner ran this in their own terminal on 2026-12-20, before amendment A2, with the live model
on dev case 08 (`User.fullName` → `name`, `User.email` → `emailAddress`):

```bash
bun run api-impact run --repo fixtures/app --old-spec fixtures/app/openapi.yaml \
  --new-spec eval/dev/08-rename-fullname-and-email.yaml
```

The owner typed `yes` at the live-command confirmation and `approve` at the gate. The terminal
output, pasted by the owner, is saved unedited in
[`runs/20261220-081520-6ec4/console.txt`](../../runs/20261220-081520-6ec4/console.txt).

What the owner saw at the gate (from that file):

- `Status: ready`; 2 `[fix]` changes; 4 locations, each `FIXED attempts=1`
  (`src/api/types.ts:8`, `:9`, `src/lib/mappers.ts:35`, `:36`);
- `tsc --noEmit: pass`, `bun test: pass`;
- a diff of 2 files, 4 lines removed and 4 added, headed
  `Diff (SHA-256 939a22efbbbb40fcade401b9bac84d02e2b2e5eb2795cd75c98f7b45d8054573)`.

What was recorded and published:

| Check | Observed |
|---|---|
| `approval.json` | `decision: approve`, `diffSha256: 939a22ef…4573`, `timestamp: 2026-12-20T08:21:12.383Z`, `approver: owner` |
| `shasum -a 256 runs/20261220-081520-6ec4/diff.patch` | `939a22ef…4573`, the hash shown at the gate |
| `log.txt` | `gate: approve (diff SHA-256 939a22ef…4573)`, then `publish: draft PR opened` |
| Commands printed | `gh repo clone`, `git checkout -b api-impact/20261220-081520-6ec4 origin/main`, `git apply --index -`, `git commit`, `git push origin api-impact/20261220-081520-6ec4`, `gh pr create --draft …` |
| Pull request | <https://github.com/chethangowda-git/api-impact-sandbox/pull/1>: draft, head `api-impact/20261220-081520-6ec4`, base `main`, commit `cced77b`, 2 files, +4/−4 |

Claude Code checked the PR with `gh` after the owner said it was approved: its changed lines were
identical to `diff.patch`. Claude Code did not type the approval.

## Other gate outcomes that ran

- Every evaluation case (dev twice, held-out once) used `--auto-defer`; each `approval.json`
  says `defer`. The blocked cases (dev 11, held-out 12) were offered only refuse or defer.
- SEEDED controlled failure (`runs/SEEDED-controlled-*`): status `blocked`, empty diff
  (SHA-256 `e3b0c442…b855`, the hash of an empty string), defer recorded by `--auto-defer`.
- After A2, `runs/replay-dry-run-08/` replayed the saved dev answers for case 08 with `approve`
  piped on stdin. The gate printed
  `stdin is not an interactive terminal: approve is not offered (amendment A2); refuse or defer only.`
  and recorded `defer`. The replayed diff had the same SHA-256 as the PR run (`939a22ef…4573`).

## Limits of the gate (known, not fixed)

- The approval binds the diff text only. It does not include the run id, the status, or the base
  commit, and `approval.json` is not re-read before publishing; the in-memory record is used
  (review finding M6).
- `approver` is always written as `owner`, including for `--auto-defer` and for a non-interactive
  defer. The record does not distinguish a typed decision from one written by the code.
- "Interactive terminal" is checked with `process.stdin.isTTY`. It shows that a terminal is
  attached, not who is typing.
- The PR run happened before A2. It shows the pre-A2 gate, which would also have accepted a piped
  `approve` (finding M5); the owner typed it.
