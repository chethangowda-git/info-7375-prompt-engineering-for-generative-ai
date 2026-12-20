# Transfer reflection — API Impact

> Written 2026-12-20 from the owner's (Chethan Gowda GT) answers in chat; Claude Code wrote
> them down and added the evidence links. The judgments and the decision are the owner's.

## What I would hand to an agent more readily

- Scaffolding and boilerplate.
- Writing tests from a contract.
- Implementing code to pass those tests.
- Drafting documents from evidence that already exists.

## What I will keep practicing myself

- Writing contracts and test cases.
- Reading and judging AI-written code.
- Designing evaluations that can say no.
- Scoping a project to the time I have.

## Decision: NARROW

Ship only for the scope the evidence covers: TypeScript frontends with hand-written types, and
OpenAPI specs that declare renames (`x-renamed-from` on fields, endpoints and parameters,
`x-enum-renames` on enums). Everything else is refused.

(Note added by Claude Code: the code itself refuses unmarked removals, type changes and other
unsupported spec changes. Turning away other frontends or languages is a scope rule for whoever
runs the tool; no check in the code enforces it.)

Reasons, from [`evidence.md`](evidence.md):

- **Tested on one SYNTHETIC app only.** Every case ran against `fixtures/app/`; no real
  codebase was tried ([evidence.md](evidence.md), header and
  [thresholds](evidence.md#thresholds-from-the-brief-against-the-held-out-result)).
- **It ties grep on found breaks and wins only on false flags.** Both found every planted break
  on both splits, so the criterion "beats a grep baseline on found breaks" was not met; API
  Impact had 0/17 false flags against grep's 26/43 on held-out
  ([grep baseline](evidence.md#grep-baseline-found-breaks-criterion-not-met)).
- **Too few live runs to know how the model varies.** Held-out was run live once
  ([held-out](evidence.md#held-out-evaluation-run-once-by-claude-code-at-the-owners-instruction)).
  Dev was run live twice, before and after A2, and the answers were byte-identical; two samples
  on one split do not measure variation ([dev after A2](evidence.md#dev-evaluation-after-a2)).
- **The scanner is untested on destructuring and dynamic access.** The code has paths for both,
  but no test or eval case exercises them
  ([what the code inspection does not show](evidence.md#what-the-code-inspection-does-not-show)).
