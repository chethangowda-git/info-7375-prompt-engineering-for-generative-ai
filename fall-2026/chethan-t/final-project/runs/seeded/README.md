# SEEDED controlled-failure replays (CONTRACT R12.1)

Hand-written replay responses, labeled SEEDED. They are not model output; no model was called.
Both are run against dev case 01 (User.fullName -> name), whose scanner locations are
`src/api/types.ts:9` and `src/lib/mappers.ts:35`. Each folder holds four responses, enough
for 2 attempts at each of the 2 locations.

- `SEEDED-line-past-end/`: every response cites `src/lib/mappers.ts` line 73; the file has 72 lines.
- `SEEDED-before-mismatch/`: every response cites line 35 of `src/lib/mappers.ts` with the
  quoted text `    displayName: user.fullname,` (lowercase n); the real line is
  `    displayName: user.fullName,`.

Expected result (premortem): every edit is blocked by the R5.4 citation check, no file changes,
the diff is empty, and no location can be approved at the gate.
