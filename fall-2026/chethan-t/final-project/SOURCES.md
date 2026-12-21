# Sources — API Impact

> Drafted 2026-12-20 by Claude Code from the commit history, file headers and installed package
> metadata. The owner has not yet reviewed this draft. The packet files
> ([`brief.md`](docs/packet/brief.md), [`action-surface.md`](docs/packet/action-surface.md),
> [`data-boundary.md`](docs/packet/data-boundary.md), [`premortem.md`](docs/packet/premortem.md))
> and [`CONTRACT.md`](CONTRACT.md) say they were "drafted with Claude from my answers in a
> claude.ai chat; see SOURCES.md": this file says who wrote what. The chat answers themselves
> are not in the repo.

## Who wrote what

Three authors appear in this project: the owner (Chethan Gowda GT), Claude in a claude.ai chat,
and Claude Code working in this folder.

### The owner

- The project idea, and the answers from which the packet and contract were drafted. Those chat
  answers are **not in this repo**; they are recorded only if the owner adds them.
- The design of the 14 SYNTHETIC cases (7 dev, 7 held-out) and the choice of failure cases:
  09, 11, 13 (dev) and 10, 12, 14 (held-out).
- Every decision recorded in the repo: the one-time exceptions (r05 line 122, amendment A1,
  creating `docs/packet/audit-note.md`, amendment A2, the drift-test edit, the wording of the
  "drafted with Claude" line in five owner files), approval of the live
  `claude -p` command and the reviewer command, the instruction to run held-out once, and the
  pushes.
- The four predictions and the judgment of all 25 review findings in
  [`docs/packet/audit-note.md`](docs/packet/audit-note.md), given in chat and written down by
  Claude Code.
- The grader prompt used for the independent review (in
  `runs/review/review-2026-12-20T09-21-52Z.md`).
- The PR run `20261220-081520-6ec4`: run in the owner's own terminal, with `yes` and `approve`
  typed by the owner; its terminal output in `runs/20261220-081520-6ec4/console.txt` was pasted
  by the owner.

### Claude in chat (claude.ai), before any code

Committed in `537552be` (2026-12-19):

- Drafts of `docs/packet/brief.md`, `action-surface.md`, `data-boundary.md`, `premortem.md` and
  `CONTRACT.md`, from the owner's answers.
- The SYNTHETIC frontend in `fixtures/app/` (React + TypeScript, its tests and `openapi.yaml`).
- The 14 eval spec variants in `eval/dev/` and `eval/held-out/`, and both `answer-key.json` files.

`CLAUDE.md` (the rules for Claude Code) was committed in the same commit; this draft does not
record who wrote it.

### Claude Code, in this folder

- All code in `src/` and all tests in `tests/` (contract tests first in `1eb7b4da`, then the
  implementation in later commits), `package.json`, `tsconfig.json`, `bunfig.toml`.
- The text of amendments A1 and A2 in `CONTRACT.md` and the change to
  `fixtures/app/api-impact.config.json` (A1), each approved by the owner as a one-time exception.
- The SEEDED replay responses in `runs/seeded/` (hand-written, not model output) and the SEEDED
  answer key used by the scorer tests, `tests/seeded/SEEDED-answer-key.json`.
- `README.md`, `FRICTIONAL.md`, and the text of `docs/packet/audit-note.md` (content from the
  owner).
- These drafts: `docs/packet/plan.md`, `gates.md`, `evidence.md`, `artifact.md` and this file.
- `frictional-run.json`, the test path fix in `tests/helpers.ts`, `tests/r07-gate.test.ts` and
  `tests/r10-sandbox-init.test.ts` (`db9d4643`), the restructuring of `FRICTIONAL.md` under the
  five rubric rows, and `LICENSE` (MIT; the owner named the copyright holder).
- The evaluation runs, the SEEDED runs, the replay run and the independent review run, as
  described in [`docs/packet/evidence.md`](docs/packet/evidence.md).

### Claude, as the model inside the tool

Every response in `runs/*/model/<n>.json` from a live run was produced by `claude -p` with its
tools disabled. They are saved unedited, each with its date. Files under `runs/seeded/` and the
`SEEDED-*` runs are not model output.

## Third-party software

Versions and licenses read from each package's installed `package.json` on 2026-12-20.

### This tool (`package.json`)

| Package | Version | License | Use |
|---|---|---|---|
| ts-morph | 28.0.0 | MIT | parsing and type resolution in the scanner |
| yaml | 2.9.1 | ISC | reading OpenAPI specs and eval cases |
| typescript | 5.9.3 | Apache-2.0 | type check of this tool (dev) |
| @types/bun | 1.5.0 | MIT | Bun type definitions (dev) |

### The SYNTHETIC fixture app (`fixtures/app/package.json`)

| Package | Version | License |
|---|---|---|
| react | 19.3.1 | MIT |
| react-dom | 19.3.1 | MIT |
| vite | 8.4.4 | MIT |
| @vitejs/plugin-react | 6.3.1 | MIT |
| typescript | 7.1.2 | Apache-2.0 |
| yaml | 2.9.1 | ISC |
| @types/bun | 1.5.0 | MIT |
| @types/react | 19.3.4 | MIT |
| @types/react-dom | 19.3.0 | MIT |

Transitive dependencies were not listed or checked. `node_modules` is not committed.

### Tools used, not redistributed

| Tool | Version | Use |
|---|---|---|
| Bun | 1.4.5 | runtime and test runner |
| Claude Code (`claude`) | 2.1.353 | live model calls (`claude -p`), under the owner's Claude account and Anthropic's terms |
| GitHub CLI (`gh`) | 2.101.0 | creating the sandbox repo and opening the draft PR, under the owner's GitHub login |
| VHS ([charmbracelet/vhs](https://github.com/charmbracelet/vhs)) | 2.0.1 | recording the demo video from [`demo/demo.tape`](demo/demo.tape); MIT license, read from its installed `LICENSE` file on 2026-12-20 |
| FFmpeg (`ffmpeg`, `ffprobe`) | 9.1 | encoding the demo video (used by VHS) and reading its duration |
| Frictional ([nikbearbrown/frictional](https://github.com/nikbearbrown/frictional)) | commit `ad1df6f` | self-audit before submission, and the clean-container run of [`frictional-run.json`](frictional-run.json); no license file in that repo at `ad1df6f` |
| Docker Desktop, image `oven/bun:1.4.5` | 28.3.3 | the container Frictional ran the README's commands in |

The licenses of Bun, Claude Code, `gh`, FFmpeg and Docker Desktop were not checked.

### Demo recording

`api-impact-demo-final.mp4` (linked from [`README.md`](README.md#demo); the MP4 is not in git)
is a scripted terminal recording made with VHS. Claude Code wrote `demo/demo.tape`, including its
first-person narration lines, from the owner's list of steps. The narration is typed on screen as
`#` comments; the video has no audio track. Step 3 replays real saved model answers from the dev
eval run (`runs/eval-dev-2026-12-20T01-29-25-788Z/`), labeled on screen, with `--dry-run`.

## Course repository

This folder sits in the INFO 7375 course repository, whose root `LICENSE` (MIT) and
`ATTRIBUTION.md` are unchanged by this project. The course `AGENTS.md` asks for Python; the final
project allows any language, and this tool is TypeScript on Bun (see [`README.md`](README.md)).
