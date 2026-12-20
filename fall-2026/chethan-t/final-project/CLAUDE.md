# API Impact — rules for Claude Code

- Work only inside this folder (`fall-2026/chethan-t/final-project/`). Never run `git init`.
  Only `git add` paths inside this folder.
- Read `docs/packet/*.md` and `CONTRACT.md` before starting any task.
- Never edit `docs/packet/`, `CONTRACT.md`, `fixtures/app/` or anything under `eval/`.
  They were written by the owner before any code.
- Never open `eval/held-out/` or any `answer-key.json` yourself. Only the scorer reads them,
  at runtime, after a run.
- Never edit files in `tests/` after they are committed. If a test looks wrong, stop and tell me.
- Never push, merge or touch git remotes, except `sandbox-init` and an approved PR at the gate,
  and only after showing me the exact command and getting "yes".
- Never commit credentials, `.env` files, caches, `node_modules`, scratch copies or MP4s.
- The fix agent calls the model only through `claude -p` with all of its tools disabled.
- Label seeded or mock data SEEDED in file names and output.
- Toolchain: TypeScript on Bun, ts-morph for parsing, `bun test` for tests. (The final project
  allows any language; the course AGENTS.md Python rule is noted in the README.)
- End every task with: files changed, exact commands run with their output, and what you did
  NOT verify.
