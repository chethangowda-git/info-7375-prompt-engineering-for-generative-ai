# 1. Brief

## Executive summary

This is the one-page description of the job-search agent: what it is for, who it works for, and what it is never allowed to do. Read it first; the other nine documents in this packet assume it.

The agent watches three public job boards for a fictional international student, Arjun Mehta, and proposes a short list of postings worth applying to. It does not apply. Nothing on the list counts until Chethan approves it, and an approval covers only the exact list he saw. On Dec 12, 2026 the agent proposed one posting; Chethan refused it.

## What the agent does

- **For whom:** Arjun Mehta, a fictional persona: about 3 years of frontend-focused software engineering (Angular, TypeScript), needs visa sponsorship and an E-Verify employer. Persona line: [FILTER.md](../../js3-filter-tool-score/FILTER.md).
- **Where it looks:** ATLAS SP and HubSpot (Greenhouse) and Analytic Partners (Lever), through their public board APIs only. Board list: [JS2 GATE.md](../../js2-loop-tools-diff/GATE.md).
- **What it produces:** a proposal: a shortlist of at most 10 postings, bound to a fingerprint, waiting for Chethan's yes or no ([APPROVAL.md](../APPROVAL.md)).
- **What it never does:** apply, email, message, or log in anywhere; fetch outside the allow-list; store other people's data; use Chethan's real résumé ([REGISTER.md](../REGISTER.md), section "Never").

## How it grew

| Assignment | What it added | Where |
|---|---|---|
| JS1 | the contract: inputs, outputs, one board (Klaviyo), rule verdict vs Claude verdict | [JS1 CONTRACT.md](https://github.com/chethangowda-git/info-7375-prompt-engineering-for-generative-ai/blob/js1-chethan-g/fall-2026/chethan-t/js1-contract-and-watch/CONTRACT.md) |
| JS2 | the loop, three boards, the permission policy | [JS2 PERMISSIONS.md](../../js2-loop-tools-diff/PERMISSIONS.md) |
| JS3 | the six-check filter (v1.4) and the scorer | [JS3 FILTER.md](../../js3-filter-tool-score/FILTER.md) |
| JS4 | the plan, claim checks, memory across days | [JS4 README.md](../../js4-plan-evidence-memory/README.md) |
| JS5 | the approval gate, the AI-use register, the supervised run | [APPROVAL.md](../APPROVAL.md), [REGISTER.md](../REGISTER.md), [the assignment](../ASSIGNMENT.md) |

## The rest of the packet

[2 Data boundary](02-data-boundary.md) · [3 Action-surface map](03-action-surface-map.md) · [4 Plan](04-plan.md) · [5 Gates](05-gates.md) · [6 Premortem](06-premortem.md) · [7 Evidence](07-evidence.md) · [8 Artifact](08-artifact.md) · [9 Audit note](09-audit-note.md) · [10 Transfer reflection](10-transfer-reflection.md)

Beside the packet: [README.md](../README.md) (language, toolchain, exact commands, what ran) · [SOURCES.md](../SOURCES.md) (where each part came from, mine or Claude's) · [SIGNOFF.md](../SIGNOFF.md) (the sign-off, signed Dec 14)
