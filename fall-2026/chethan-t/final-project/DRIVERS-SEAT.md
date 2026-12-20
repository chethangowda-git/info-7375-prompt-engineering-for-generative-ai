# Driver's seat — API Impact

> Owner: Chethan Gowda GT. Written 2026-12-20 from the owner's answers in chat; Claude Code
> wrote them down. Details of authorship are in [`SOURCES.md`](SOURCES.md).

## What Claude did

**Claude in a claude.ai chat**, before any code:

- drafted the packet (brief, action surface, data boundary, premortem) and the contract from my
  answers;
- wrote the SYNTHETIC app in `fixtures/app/`;
- wrote the 14 eval cases and both answer keys.

**Claude Code**, in this folder:

- wrote the tests from the contract, then the implementation to pass them;
- ran the evaluations, the SEEDED controlled failure and the replay check
  ([`evidence.md`](docs/packet/evidence.md));
- drafted the documents from the evidence (plan, gates, evidence, artifact, SOURCES, README);
- ran the independent read-only review (`runs/review/review-2026-12-20T09-21-52Z.md`).

## What stayed mine, and why

| Decision | Where it is recorded |
|---|---|
| Approving at the gate | `runs/20261220-081520-6ec4/approval.json`, [`gates.md`](docs/packet/gates.md) |
| Deciding the cases, the thresholds and the design | [`brief.md`](docs/packet/brief.md), [`CONTRACT.md`](CONTRACT.md), `eval/` |
| Judging the audit findings | [`audit-note.md`](docs/packet/audit-note.md) |
| The narrow decision | [`transfer-reflection.md`](docs/packet/transfer-reflection.md) |

Each of these is a judgment about risk or evidence that I am accountable for, so it stayed with
me.
