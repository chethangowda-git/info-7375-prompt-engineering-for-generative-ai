# API Impact

When a backend's OpenAPI spec changes, API Impact finds the frontend code that breaks, has
Claude propose a fix for each confirmed line, checks every fix with `tsc` and the tests, and
opens a draft pull request only after the owner approves the exact diff.

**Status: tests only. Nothing is implemented yet.** The tests in `tests/` were written from
`CONTRACT.md` before any implementation, and they fail.

- What it is for, and what it is not for: `docs/packet/brief.md`
- Rules the code must follow: `CONTRACT.md`
- Target: the SYNTHETIC app in `fixtures/app/` (no real company, user or customer data)

## Commands (planned, see CONTRACT.md §1)

```bash
bun install
bun run api-impact run --repo fixtures/app --old-spec <file> --new-spec <file> [--replay <dir>] [--dry-run] [--keep] [--auto-defer]
bun run sandbox-init
bun run eval --split dev
bun test
```

## Language note

The course `AGENTS.md` asks for Python and its standard library. The final project allows any
language, and this tool is TypeScript on Bun, with ts-morph for parsing and `bun test` for
tests (see `CLAUDE.md`). Claude is still the only model provider, called through `claude -p`
with all of its tools disabled.
