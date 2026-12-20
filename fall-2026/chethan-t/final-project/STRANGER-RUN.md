# Stranger run — API Impact

> Written 2026-12-20 by Claude Code from the tester's report, as relayed by the owner (Chethan
> Gowda GT). Claude Code did not watch the run, and none of its output is in this repo.

## Who

- **Tester:** Kothuri Venkata Srujan, named here with their consent.
- **When:** 2026-12-20, about 15 minutes.
- **Machine:** MacBook Air, macOS 27.2, as reported by the tester.
- **How:** alone, from the README. The owner was not present, and the tester was not added as a
  collaborator on the sandbox repo.
- **Scope:** replay + `--dry-run` only. No live model call, no GitHub login, no pull request.

## What they did and what they saw

| Step | What happened (tester's report) |
|---|---|
| Install Bun | Bun installed, but `bun` was not found until they ran `exec /bin/zsh` (a new shell). |
| Clone | The README's clone line was a placeholder (`git clone <course repo URL>`), and the project exists only on branch `api-impact-chethan-t`, so a plain clone followed by `cd` failed. They used `git clone -b api-impact-chethan-t …`. |
| `bun install` at the root and in `fixtures/app` | Worked. |
| `bun test` | Output not saved. The tester recalls roughly 130 passing and none failing; the exact numbers are not verified. (The suite has 138 tests at this commit.) |
| Replay + `--dry-run`, with `approve` typed at the gate | Worked: status `ready`, decision `approve`, publish `not published (dry-run)`. The run folder `runs/20261220-193222-70b5` is on the tester's machine, not in this repo. |

## Where they got stuck or confused

1. `bun` was not on the PATH until they opened a new shell.
2. The clone URL was a placeholder, and the branch name was not given.
3. The fresh-clone steps were buried below internal detail in the README.

## What I changed

- **README:** a short "Quick start (fresh clone)" section now sits at the top, with the real
  clone command (`git clone -b api-impact-chethan-t https://github.com/chethangowda-git/info-7375-prompt-engineering-for-generative-ai.git`),
  the exact `cd` path, and "open a new terminal after installing Bun". The placeholder in
  "From a fresh clone" was replaced with the same command.
- **`docs/packet/data-boundary.md` and `docs/packet/action-surface.md`:** they now say the
  stranger ran alone, replay + dry-run only, with no collaborator access and no pull request.
- **`SIGN-OFF.md`:** set to SIGNED, noting the stranger run covered replay + dry-run only.

## What this run does not show

- A live `claude -p` run, `sandbox-init` or a real pull request from another machine.
- Exact test numbers: the tester's `bun test` output was not saved.
- The tester typed `approve` themselves. In dry-run that publishes nothing (no GitHub call);
  for a real pull request only the owner approves.
