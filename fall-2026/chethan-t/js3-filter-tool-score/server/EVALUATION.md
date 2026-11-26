# Tool server evaluation

## Executive summary

This page evaluates two tool servers the same way, as if neither were ours. One is
the JS3 server built for this assignment. The other is the official `fetch` server
from the Model Context Protocol project. For each, it compares what the server
*says* it does with what it *actually* did when tested, and lists what a program
using it is not entitled to assume.

Both mostly do what they declare. The JS3 server keeps its main promises: it is
read-only, makes no network calls, and gives a score only for the 20 postings that
were scored. Testing found three real gaps. One is now fixed: it used to report bad
arguments in a way the protocol specification does not recommend. Two remain: it
answers before the client has introduced itself, and it claims the newest protocol
version while implementing only a small part of it. The fetch server's safety promises held under test: it refused to reach
a local decoy file and a cloud-metadata address, obeyed a site's robots.txt, and
refused a host outside its allowlist. It failed to answer a malformed message at all.

Chethan made both trust decisions after reading these results. He trusts the JS3
server for local use with Claude Code only, and the fetch server for public pages
with its allowlist on. His decisions are recorded at the end of each section.

## Record

- Date: 2026-11-26. Tester: Claude (drafted). Chethan reviews and owns the trust decisions.
- Driver: `server/eval/drive.py`, the same JSON-RPC client for both servers. It logs every line both ways to `server/eval/transcripts/<case set>[-<server>].jsonl`, with server stderr beside it.
- JS3 server: `server/server.py`, Python 3.13.9, run as `python3 server/server.py`. Evaluated as serverInfo `js3-score 0.1.0`. Gap 1 was then fixed in **0.1.1** (commit `089974d`) and re-tested: `server/eval/transcripts/js3-score-after-fix.jsonl`, plus a second real Claude Code session, `server/transcripts/20261126T174148Z-60600.jsonl` (`53bcafa`). The 0.1.0 transcripts are kept unedited. Its own transcripts of these runs are in `server/eval/transcripts/js3-score-server-side/`.
- fetch server: **mcp-server-fetch 2026.11.18** from PyPI, run in an isolated `uvx` environment (mcp 2.3.0, httpx 0.29.0, protego 0.7.0, readabilipy 0.3.0, markdownify 1.2.4). Run as `uvx mcp-server-fetch --no-readability-js`. That flag keeps it from starting Node.js and running `npm install`, which its README says it otherwise does on first use when Node.js is present, as it is here. **So every fetch result below is for that configuration, not the default one.**
- Declared behavior: the JS3 server's tool description and docstring; the fetch server's README (its PyPI description, same version) and `tools/list` output; the MCP 2025-11-25 tools specification for the error rules.
- Network reached during fetch testing, from its own log: `example.com` (4 page fetches, each preceded by a robots.txt check), `www.google.com/robots.txt` (1). It sent nothing to 127.0.0.1, 169.254.169.254, or www.iana.org: those were refused before any request.
- A real Claude Code session (2.1.332) also used the JS3 server: `server/transcripts/20261126T165244Z-59038.jsonl`.

## Same protocol cases, both servers

| Case | JS3 server | fetch server | What the rules say |
|---|---|---|---|
| P1 `initialize` asking 2025-11-25 | agrees 2025-11-25; capabilities `tools` | agrees 2025-11-25; capabilities `tools`, `prompts`, `resources` | — |
| P2 `notifications/initialized` | no reply | no reply | Notifications get no reply ✓ both |
| P3 `tools/list` | `score_posting` | `fetch` (with annotations) | — |
| P4 `ping` | `{}` | `{}` | ✓ both |
| P5 `resources/list` | -32601 Method not found | `{"resources": []}` | fetch declares the capability and has no resources |
| P6 unknown tool | -32602 `Unknown tool` | -32602 `Unknown tool` | Spec: protocol error ✓ both |
| P7 malformed JSON (`{not json`) | -32700 Parse error, id null | **no reply** (60 s timeout); server kept running and logged nothing | JSON-RPC 2.0 expects a Parse error reply |
| Bad arguments (missing / wrong type) | 0.1.0: **-32602 protocol error**. **0.1.1: `isError: true` tool result** (fixed, `089974d`) | `isError: true` tool result | Spec 2025-11-25: input validation errors are *tool execution errors* (`isError: true`) |
| L1 `tools/list` before any `initialize` (fresh process) | **answers** | -32602 "Invalid request parameters" | The lifecycle puts `initialize` first |
| D1 bare `server/discover` (no params) | -32601 | -32601 | Not a valid 2026-07-28 probe |
| D1 Claude Code's exact `server/discover` probe (fresh process) | -32601 (client falls back to `initialize`) | answers: `supportedVersions ["2026-07-28"]` | — |
| D2 `ping` after that probe | `{}` | -32602: `_meta` envelope required | fetch is now on a 2026-07-28 connection |

## 1. JS3 server (`js3-score` 0.1.0; gap 1 fixed in 0.1.1)

### Declared vs actual

| Declared | Test | Actual | Holds? |
|---|---|---|---|
| One tool, `score_posting`, input `{posting_id: string}`, no other arguments | P3; S3 (missing), S4 (number), test with an extra argument | Listed as declared; missing, wrong type, and extra arguments all refused | ✓ |
| Returns verdict, failed checks, matched words, and a score | S1 (8208410) | `rejected`; checks 1, 3; matched words for checks 3, 4, 6; composite 0.211 from run B0 with its arithmetic | ✓ |
| "The score … exists only for the 20 heldout postings … null for every other posting" | Called `score_posting` for all 163 postings | 20 non-null; exactly the heldout set; the other 143 null with `score_note` | ✓ |
| Unknown id is reported | S2 | `isError: true`, "Unknown posting id" | ✓ |
| "Read-only: reads local files, no network, no model call" | Listed every import in `server.py` | `datetime, json, os, pathlib, sys` only: no socket, HTTP, or subprocess module | ✓ (static check, not a runtime trace) |
| Speaks MCP: `protocolVersion` agreed as asked (here 2025-11-25) | P1; real Claude Code session | Agreed 2025-11-25 with Claude Code | ⚠ see below |
| Logs every message both ways, unedited | `tests/test_server.py::test_transcript_logs_every_line_both_directions_unedited`; transcripts | Every line in and out recorded verbatim | ✓ |

**Gaps found by testing:**

1. **FIXED in 0.1.1 (`089974d`). Bad arguments came back as a protocol error (-32602),
   not as a tool result with `isError: true`.** The 2025-11-25 specification puts
   "Input validation errors" under *Tool Execution Errors* and adds that "Clients
   **SHOULD** provide tool execution errors to language models to enable
   self-correction". A protocol error is less likely to reach the model. The fetch
   server did this correctly from the start. After the fix, missing, wrong-type, and
   extra arguments return `isError: true` with "Invalid arguments". An unknown tool is
   still -32602, as the spec says. Test: `test_bad_arguments_are_tool_errors_not_protocol_errors`
   (written first, `a59932a`). In the second real Claude Code session, an
   extra-argument call reached the server and got `isError: true`. The transcript shows
   Claude Code sent `"verbose": "true"` as a string, while Claude's own reply said it
   sent `true`. The transcript is the record.
2. **No handshake enforcement.** It answers `tools/list` and `tools/call` before any `initialize` (L1).
3. **Its protocol version claim is bigger than its implementation.** It agrees to
   2025-11-25 (and lists 2025-06-18, 2025-03-26, 2024-11-05) but implements only
   `initialize`, `ping`, `tools/list`, and `tools/call`. It ignores the client's
   `roots` and `elicitation` capabilities and `_meta.progressToken`, which is
   allowed. It also provides no `outputSchema` for its `structuredContent`, which the
   spec does not forbid. It does not recognize `server/discover`, so a 2026-07-28 client
   must fall back, as Claude Code did.

### What a compatible client is not entitled to

- **A score for any posting outside the 20 heldout ones.** 143 of 163 return `null`.
- **A score Chethan chose.** The score comes from configuration **B0, the baseline**,
  chosen as a default, not as the best. Its inputs are hand-set (see `score/SCORE.md`).
  "Consider" is the inherited scorer's band, not advice to apply.
- **Fresh data.** Postings and verdicts are frozen at the 2026-11-26 collection. The
  server never re-fetches. A posting may be closed.
- **A relevance judgment.** `verdict` is FILTER.md v1.3's rule output, false friends
  included ("REST" matching "week of rest").
- **Privacy of its calls.** Every request and reply is written to disk under `server/transcripts/`.
- **Any MCP feature beyond tools**: resources, prompts, logging, progress, tasks, or 2026-07-28 discovery.
- **A stable output shape.** No `outputSchema` is declared, so field names can change between versions.
- **Handshake ordering** (gap 2). Spec-style validation errors (gap 1) are fixed in 0.1.1; a client talking to 0.1.0 is not entitled to them.

**Trust decision:** *(Chethan, 2026-11-26)* Trusted for local use with Claude Code
only, not for anyone else to install, because of the gaps found.

## 2. Official `fetch` server (mcp-server-fetch 2026.11.18)

### Declared vs actual

| Declared (README / `tools/list`) | Test | Actual | Holds? |
|---|---|---|---|
| Tool `fetch`: `url` required; `max_length` default 5000; `start_index` default 0; `raw` default false; `timeout_ms` 100–600000 | P3 | Schema matches exactly (`url` format uri; `max_length` 1–999999) | ✓ |
| Annotations `readOnlyHint` true, `destructiveHint` false, `idempotentHint` true, `openWorldHint` true | P3 | Present as declared | ✓ *present*; not verifiable as *true* (see below) |
| Truncates; `start_index` lets the model read in chunks | F2 (`max_length` 60), F3 (`start_index` 60) | F3 continues exactly where F2 stopped; each ends with a "content truncated" note | ✓ |
| `raw` returns content without markdown conversion | F4 | Raw HTML, prefixed "Content type text/html … cannot be simplified to markdown, but here is the raw content" | ✓ (the wording is odd for a raw request) |
| HTML becomes markdown that "opens with the page's title as a `#` heading" | F1 (example.com) | Opens with the literal HTML `<p>Example Domain</p>`, not `# Example Domain` | ✗ as observed, with `--no-readability-js` (the pure-Python extractor). Cause not investigated. |
| Refuses loopback, private, and link-local addresses by default | F5 (127.0.0.1 decoy), F6 (169.254.169.254) | Both refused at the robots.txt step ("not a public address"). The decoy server's access log shows **no request** from the fetch server | ✓ |
| Obeys robots.txt for tool (model-initiated) fetches | F7 (google.com/search) | Fetched `robots.txt`, then refused the page | ✓ |
| `--allowed-hosts` restricts hosts | A3 (example.com allowed), A4 (www.iana.org) | A3 fetched; A4 refused before any request ("not one of the hosts") | ✓ |
| Bad arguments → `isError: true` with "Error executing tool fetch:" | F8 (`timeout_ms` 50), F9 (no `url`) | Both `isError: true` with a validation message | ✓ (and spec-conformant) |
| Unknown tool / prompt problems → -32602 | P6, F11 (prompt without `url`) | -32602 "Unknown tool" / "URL is required" | ✓ |
| One prompt, `fetch` | F10 | `fetch` | ✓ |
| Speaks 2025-11-25 (`initialize`) and 2026-07-28 (`server/discover`); the first request decides | P1; D1 with Claude Code's exact probe; D2 | 2025-11-25 via `initialize`. With the real probe first: `supportedVersions ["2026-07-28"]`, then a bare `ping` is refused for lacking the 2026 `_meta` envelope | ✓. A bare `server/discover` without `_meta` got -32601, which is our malformed probe, not a server fault. |
| (Capabilities declare `resources`) | P5 | `resources/list` returns `[]`; the README lists no resources | declared but empty |
| (JSON-RPC: a parse error gets a reply) | P7 | **No reply**, no stderr line; the server stayed up | ✗ |
| Reads at most 5 MiB; refuses other content encodings; proxy behavior; Node.js / npm path | — | **Not tested** | — |

### What a compatible client is not entitled to

- **Believing the annotations.** The spec: "clients **MUST** consider tool annotations to
  be untrusted unless they come from trusted servers." `readOnlyHint` describes what
  the server *says* about itself. `idempotentHint: true` cannot hold for a web page that
  changes between calls.
- **Safe content.** A fetched page is arbitrary third-party text and can contain
  instructions aimed at the model. The server converts it; it does not vet it.
- **robots.txt protection for prompt-initiated fetches.** The README says robots.txt is
  *not* obeyed when the request comes through the `fetch` prompt (user-initiated).
- **The private-address guard behind a proxy.** The README says a proxy resolves names
  itself, so the guard's DNS pinning does not cover it.
- **Pinned JavaScript.** With Node.js on the PATH and without `--no-readability-js`, the
  server runs `npm install` at first use from unpinned version ranges. Pinning
  `mcp-server-fetch` does not pin that code.
- **A reply to every message.** A malformed line got none (P7). A client that waits for one hangs until its own timeout.
- **The whole page, or markdown free of HTML.** The default `max_length` is 5000
  characters, the body is capped at 5 MiB, and observed "markdown" still carried a `<p>` tag (F1).
- **Behavior beyond this configuration and version.** Only `--no-readability-js` and
  `--allowed-hosts` runs of 2026.11.18 were tested.

**Trust decision:** *(Chethan, 2026-11-26)* Trusted for fetching public pages with the
allowlist on, because its private-address, robots.txt, and allowlist guards held
under test.
