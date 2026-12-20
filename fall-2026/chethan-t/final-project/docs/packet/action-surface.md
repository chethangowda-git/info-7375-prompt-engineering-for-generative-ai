# Action-Surface Map — API Impact

> Written 2026-12-19, before any code exists. Drafted with Claude from my answers in a claude.ai chat;
> see SOURCES.md. Every rule marked **enforced** must have a test.

## Who holds authority

- **Owner (Chethan Gowda GT):** runs the tool and is the only approver at the gate.
- **Stranger-run tester:** ran the tool alone from the README on 2026-12-20, replay + dry-run
  only. Not added as a collaborator on the sandbox repo; no pull request. The tester typed
  approve at the gate themselves; in dry-run that makes no GitHub call. (Updated 2026-12-20
  after the stranger run; see STRANGER-RUN.md.)
- **Fix agent (Claude via `claude -p`):** may only return text (a proposed fix or a refusal).
  It runs with its own tools disabled, so it cannot read, write or run anything itself. All
  actions below are taken by the tool's code, never by the model.

## Read

| What | Authority | Rule |
|---|---|---|
| Old and new OpenAPI specs | tool | Read-only. |
| Frontend files in the scratch copy | tool | Only inside the target directory (**enforced**). |
| Spec diff, scanner, `tsc` and test output | tool | Read-only. |
| Run logs in `runs/` | tool | Read-only after the run. |
| Answer key in `eval/` | evaluation harness only | Never read by the agent loop or sent to the model (**enforced**). |

## Write

| What | Authority | Rule |
|---|---|---|
| Frontend files in the scratch copy | tool, during the loop | Only on lines the scanner confirmed (**enforced**). Never test files or specs (**enforced**). Reversible: the scratch copy is thrown away if the owner refuses. |
| Run log, saved model responses, approval record | tool | Only inside `runs/` (**enforced**). |

## Run

| What | Authority | Rule |
|---|---|---|
| `tsc --noEmit` and the frontend tests in the scratch copy | tool | Fixed allowlist. The model cannot choose or change commands (**enforced**). |
| Spec diff and scanner | tool | Deterministic code, no model involved. |

## Send

| What | Authority | Rule |
|---|---|---|
| Prompt to Claude via `claude -p` | owner's Claude Code login | Live mode only. Never includes the answer key or credentials (**enforced**). Replay mode sends nothing. |
| New branch + draft pull request | the owner's GitHub login, **after the owner's approval** (the stranger run used dry-run only and sent nothing) | Only to the configured sandbox repo, never to the default branch, and only if the approval's diff hash matches the diff shown (**enforced**). |

## Dry-run mode (`--dry-run`)

For graders and anyone without access to the sandbox repo. The full flow runs, including the
gate, but after approval the tool only prints the branch name, the pull request title and body,
and the exact diff it *would* push. It makes no GitHub call of any kind (**enforced**). Combined
with replay mode, a fresh clone runs end to end with no Claude or GitHub login.

## One-time setup

| What | Authority | Rule |
|---|---|---|
| Create the private repo `chethangowda-git/api-impact-sandbox` and push the SYNTHETIC app's base code | owner's GitHub login | Done once by a setup script that prints the exact `gh` commands and runs them only after the owner types yes. Never creates or touches any other repo (**enforced**). |

## Budget and exits

- At most 2 fix attempts per location and 20 model calls per run (**enforced**).
- Exits: every confirmed location fixed or refused; budget exhausted; owner refuses or defers
  (defer stops the run and saves the log).

## Must never do

- Merge a pull request, push to the default branch, or touch any repo other than the sandbox.
- Create any repo other than the sandbox, or make the sandbox public.
- Push a branch or open a pull request without an approval bound to the exact diff shown.
- Edit a line the scanner did not confirm, a test file, a spec, or any file outside the scratch
  copy and `runs/`.
- Let the model run commands, edit files, or decide that the run is finished.
- Send the answer key, credentials, or anything personal to the model.
- Install packages or make network calls other than `claude -p` (live mode) and the approved
  GitHub push and pull request.
