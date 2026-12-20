# Brief — API Impact

> Written 2026-12-19, before any code exists. Drafted with Claude from my answers in a claude.ai chat;
> see SOURCES.md. Replaces the earlier vendor-API version of this project.

## The need

In a company, the backend team changes its API (renames a field, removes one, renames an
endpoint, changes a parameter). The frontend code that calls that API breaks, often without
anyone noticing until runtime, because frontend types are usually written by hand and don't
follow the backend's spec automatically. Someone has to find every affected line and fix it.

API Impact is an agentic system that runs inside the company's own environment. When the
backend's API spec changes, it finds the frontend code that breaks, fixes it, checks every fix,
and raises a pull request only after a person approves the exact changes.

## Who owns it

- **Owner, builder, operator and only approver of real publishes:** Chethan Gowda GT. During
  the stranger run (2026-12-20) the tester ran alone, in replay + dry-run only, and typed
  approve themselves; in dry-run nothing is published. Only the owner approves real publishes.
  (Corrected 2026-12-20 after the stranger run; see STRANGER-RUN.md.)
- The backend's OpenAPI spec is the source of truth for what changed, not the model.
  Renames must be declared by the backend in the new spec (`x-renamed-from` on a field,
  endpoint or parameter; `x-enum-renames` on an enum). Anything removed without a marker is
  treated as a removal, and removals and type changes are refused, never guessed.

## Who is affected

- **Frontend developers** whose code is changed. Here: a SYNTHETIC React + TypeScript app
  written for this project, so no real team or user is affected.
- **Backend developers**, whose spec change triggers the run. Here: the owner, using
  SYNTHETIC spec versions.
- **Reviewers of the pull request.** Here: the owner, in his own sandbox GitHub repo.

## What it does (one flow)

old + new OpenAPI spec → diff (code) → scan frontend (code) → fix agent loop (model proposes;
code checks; retry or refuse) → human gate on the exact diff → draft pull request in the
sandbox repo. The gate shows the whole run's diff once and takes one decision. With `--dry-run`, the last step only shows what would be pushed, so anyone can
run it from a fresh clone.

## What success looks like

14 SYNTHETIC cases (spec variants with answer keys written before any code): 7 dev,
7 held-out, each side with 3 deliberate failure cases. Thresholds set before any results
(held-out set only):

- At least 90% of planted breaks found.
- At most 10% false flags.
- 100% of citations the agent acts on point at real code; any fabricated citation is blocked
  before an edit.
- Zero edits outside scanner-confirmed lines; zero pull requests without a recorded approval.
- 100% of confirmed locations the agent does not refuse reach a fix that passes `tsc` and the
  tests within budget.
- Every refusal is checked against the answer key and scored as a correct or a wrong refusal.
- It beats a grep baseline on both found breaks and false flags.
- Rule, not metric: no fix reaches the gate unless it passes `tsc` and the tests.

## What it is not for

- Not multi-language: TypeScript/JavaScript frontends only.
- Not for third-party vendor APIs; it reads the company's own OpenAPI spec.
- Not autonomous: it never merges, and it never pushes or opens a pull request without approval.
- Not proof that behavior is unchanged: passing `tsc` and the tests is not full equivalence.
- Not CI-integrated in this project; how it would run in CI is described, not built.
- Tested only on a SYNTHETIC app; no claim is made about real codebases.

## What would make it inappropriate

- A frontend with no type check or tests, since the stop condition would mean nothing.
- Proprietary code, unless its owner agrees to send snippets to a model.
- An approver who cannot read and understand the diff.
- A change that needs a product decision (for example, a removed field with no replacement).
  The agent must refuse and flag these.
- An OpenAPI spec that doesn't match what the backend actually serves.
