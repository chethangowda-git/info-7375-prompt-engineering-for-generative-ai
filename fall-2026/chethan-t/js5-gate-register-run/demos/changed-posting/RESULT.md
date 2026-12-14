# Demo: one posting changes, the old approval is refused (SYNTHETIC, SIMULATED)

## Executive summary

This demo shows that a yes covers exactly the shortlist it was given. A made-up shortlist of three postings was approved by a simulated approval (written by the demo script, not by Chethan), and the gate acted. Then one posting's title changed and the shortlist was rebuilt. The same approval was refused, because the fingerprint of the new shortlist is different.

- Before the change: **act**.
- After changing one title: **refuse**: fingerprint mismatch: approval covers 1a6ed8bf1668…, proposal is a25f26e452da…

Every posting here is SYNTHETIC and the approval is SIMULATED. No board was contacted.

## Run record

| | |
|---|---|
| Ran (UTC) | 2026-12-12T09:36:03Z |
| Command | `python3 -m gate.demos changed-posting` |
| Approval | SIMULATED, approver field 'Chethan', simulated_by "Claude Code demo script (SIMULATED approval, not Chethan's)" |
| Approved fingerprint | `1a6ed8bf16689a87a3662e63279128bf031a5bf82d1c7d2ec86641dfc02a5c7a` |
| Change | SYNTHETIC-2 title: 'Software Engineer II' → 'Software Engineer II (now: Account Executive)' |
| New fingerprint | `a25f26e452daa706315c16e64b0893a1905cd7702a80be898239e47317a0c59b` |
| Decision before / after | act / refuse |

## Reasons the gate gave after the change

- fingerprint mismatch: approval covers 1a6ed8bf1668…, proposal is a25f26e452da…
