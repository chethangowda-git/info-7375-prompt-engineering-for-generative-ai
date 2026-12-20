# Data Boundary — API Impact

> Written 2026-12-19, before any code exists. Drafted with Claude from my answers in a claude.ai chat;
> see SOURCES.md.

Labels: **public**, **synthetic**, **internal**, **personal**, **unknown**.
Rule: only public and synthetic content is ever sent to the model or committed.

## Sources and files

| Source / file | Label | Where it lives | Sent to model? | Notes |
|---|---|---|---|---|
| SYNTHETIC app: old and new OpenAPI specs, React + TypeScript frontend, its tests | synthetic | this repo, and pushed to the owner's sandbox GitHub repo | snippets only | Written for this project. No real company, user or customer data. |
| Planted breaks and failure cases | synthetic | this repo (`eval/`) | snippets only | Made by the owner. |
| Answer key (dev and held-out) | synthetic | this repo (`eval/`) | **never** | The model must never see expected answers. |
| Spec diff output | synthetic | this repo (`runs/`) | yes | Produced by code from the two specs. |
| Model responses from `claude -p` | synthetic | this repo (`runs/`) | — | Generated from synthetic inputs; each saved with its date. Used by replay mode. |
| Run logs, state, diffs | synthetic | this repo (`runs/`) | no | |
| Approval records | internal | this repo (`runs/`) | no | Decision, diff hash, timestamp and approver (the owner). |
| Sandbox repo `chethangowda-git/api-impact-sandbox` | synthetic | GitHub, **private** | no | Holds the SYNTHETIC app's base code; collaborators added only by the owner. |
| Pull requests | synthetic | the sandbox repo | no | Draft PRs on the SYNTHETIC app only. |
| Claude Code login, GitHub login | personal | the runner's own machine | — | The owner's. The stranger-run tester ran replay + dry-run only, which needs no Claude or GitHub login, and was not added as a collaborator. Never read, logged or committed by the tool. |
| Demo recording | personal | owner's machine; linked, with SHA-256 | no | Kept out of GitHub. Shows only the project terminal, editor and sandbox repo. |
| Stranger-run notes | personal | `STRANGER-RUN.md` | no | The tester is named only with their consent (given; the run was 2026-12-20, alone, replay + dry-run only, no pull request). |

No real user data, résumé, contacts or company code is used anywhere in this project.

## What leaves the machine

- **To Anthropic, in live mode only**, through the owner's Claude Code login (`claude -p`):
  the spec diff, snippets of affected frontend code, and `tsc` / test error output. Handling on
  Anthropic's side follows the owner's Claude account settings. Replay mode sends nothing.
- **Nothing goes to GitHub in `--dry-run` mode.** It shows what would be pushed instead.
- **To GitHub, only after approval**, through the owner's GitHub login: one new branch and a
  draft pull request in the sandbox repo. The stranger run (2026-12-20) used dry-run only and
  sent nothing to GitHub.

## Retention and deletion

- **Committed files** stay in the course repo as evidence. Deleting them later with a commit
  does not remove them from git history; that is acceptable only because they are synthetic.
- **Scratch copies** used during a run are deleted when the run ends unless `--keep` is passed.
- **Sandbox pull requests and branches** stay until the owner closes or deletes them.
- **Demo recording** stays on the owner's machine; only its link, filename and SHA-256 are committed.
- **Credentials** are never stored by the tool.
