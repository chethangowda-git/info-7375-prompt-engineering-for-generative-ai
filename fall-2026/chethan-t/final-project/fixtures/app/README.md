# SYNTHETIC Shop app

SYNTHETIC React + TypeScript app written for the API Impact final project (INFO 7375).
No real company, user or customer data.

- `openapi.yaml`: the backend's API spec (the base version).
- `src/api/types.ts`: hand-written API types, deliberately **not** generated from the spec,
  so they can drift from it.
- `tests/`: bun tests whose mock responses come from `openapi.yaml`'s examples at test time,
  so they fail when the frontend no longer matches the spec. Tests never name API fields.

```
bun install
./node_modules/.bin/tsc --noEmit
bun test
```
