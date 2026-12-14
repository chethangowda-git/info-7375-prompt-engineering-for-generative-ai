"""JS3 tool server: JSON-RPC 2.0 over stdio, written from scratch (no MCP SDK).

  python3 server/server.py

Transport: one JSON message per line on stdin/stdout (the MCP stdio framing).
Nothing but protocol messages is written to stdout; diagnostics go to stderr.

Methods
  initialize                 -> protocolVersion, capabilities {tools}, serverInfo
  notifications/initialized  -> (notification: no reply)
  ping                       -> {}
  tools/list                 -> one tool: score_posting
  tools/call score_posting   -> verdict, failed checks, matched words, score
Anything else with an id   -> error -32601 (method not found).
Errors follow MCP 2025-11-25: an unknown tool is a protocol error (-32602); bad
arguments or an unknown posting id is a tool result with isError: true.

What the server reads (read-only, at startup, all local files):
  ../results.json                       the filter's output (FILTER.md version recorded there)
  ../score/runs/<CONFIG>/role-scores.json   the inherited role scorer's output for one run
CONFIG defaults to "B0" (the baseline); set JS3_SCORE_CONFIG to use another run.
It never touches the network, never calls Claude, and never writes anything except
its transcript.

Transcript: every line received and every line sent is appended, unedited, to
server/transcripts/<UTC timestamp>-<pid>.jsonl as {"t", "dir": "in"|"out", "line"}.
JS3_TRANSCRIPT_DIR overrides the folder (the tests use this).
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
JS3 = HERE.parent
SERVER_INFO = {"name": "js3-score", "version": "0.1.1"}  # 0.1.1: bad arguments -> isError result
SUPPORTED_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]  # newest first
SCORE_CONFIG = os.environ.get("JS3_SCORE_CONFIG", "B0")

TOOL = {
    "name": "score_posting",
    "description": (
        "Look up one job posting collected by JS3 (ATLAS SP, HubSpot, Analytic Partners; "
        "2026-11-26) and return the rule-based filter's verdict (FILTER.md), the checks it "
        "failed, the words each check matched, and a score. The score is the inherited "
        f"Bayesian Role Scorer's composite from scoring run {SCORE_CONFIG}; it exists only for "
        "the 20 heldout postings that were scored and is null for every other posting. "
        "Read-only: reads local files, no network, no model call."),
    "inputSchema": {
        "type": "object",
        "properties": {"posting_id": {"type": "string",
                                      "description": "Greenhouse job id (e.g. 8208410) or Lever posting id"}},
        "required": ["posting_id"],
        "additionalProperties": False,
    },
}


# ------------------------------------------------------------------ data
def load_data():
    results = json.load(open(JS3 / "results.json", encoding="utf-8"))
    postings = {p["id"]: p for p in results["postings"]}
    scores, score_file = {}, JS3 / "score" / "runs" / SCORE_CONFIG / "role-scores.json"
    if score_file.exists():
        scores = {s["role_id"]: s for s in json.load(open(score_file, encoding="utf-8"))["roles"]}
    return results["filter_version"], postings, scores


FILTER_VERSION, POSTINGS, SCORES = load_data()


def score_posting(posting_id):
    p = POSTINGS.get(posting_id)
    if p is None:
        return None
    s = SCORES.get(posting_id)
    return {
        "posting_id": p["id"], "board": p["board"], "title": p["title"], "location": p["location"],
        "url": p["url"], "filter_version": FILTER_VERSION,
        "verdict": p["verdict"],
        "failed_checks": [{"check": c["check"], "name": c["name"]} for c in p["checks"] if c["result"] == "fail"],
        "cannot_tell": p["cannot_tell"],
        "matched_words": {f"{c['check']} {c['name']}": c["matched"] for c in p["checks"] if c["matched"]},
        "distinct_topic_words": sum(1 for n in p["topic_counts"].values() if n),
        "score": None if s is None else {
            "composite": s["composite"], "recommendation": s["machine_recommendation"], "reason": s["reason"],
            "run": SCORE_CONFIG, "arithmetic": s["trace"]["arithmetic"]},
        "score_note": None if s is not None else f"not scored: run {SCORE_CONFIG} scored only the heldout postings",
    }


# ------------------------------------------------------------------ JSON-RPC
def ok(mid, result):
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def err(mid, code, message):
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}


def handle(msg):
    """Return the reply dict, or None for a notification."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return err(msg.get("id") if isinstance(msg, dict) else None, -32600, "Invalid Request")
    mid, method, params = msg.get("id"), msg["method"], msg.get("params") or {}
    if "id" not in msg:  # a notification: never answered, whatever its method
        return None
    if method == "initialize":
        asked = params.get("protocolVersion")
        version = asked if asked in SUPPORTED_VERSIONS else SUPPORTED_VERSIONS[0]
        return ok(mid, {"protocolVersion": version, "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": SERVER_INFO})
    if method == "ping":
        return ok(mid, {})
    if method == "tools/list":
        return ok(mid, {"tools": [TOOL]})
    if method == "tools/call":
        if params.get("name") != TOOL["name"]:
            return err(mid, -32602, f"Unknown tool: {params.get('name')!r}")
        args = params.get("arguments") or {}
        pid = args.get("posting_id")
        if not isinstance(pid, str) or set(args) - {"posting_id"}:
            # MCP 2025-11-25, Tools > Error Handling: input validation errors are tool
            # execution errors (isError: true), not protocol errors.
            return ok(mid, {"content": [{"type": "text", "text": "Invalid arguments: expected {\"posting_id\": string}"}],
                            "isError": True})
        out = score_posting(pid)
        if out is None:
            return ok(mid, {"content": [{"type": "text", "text": f"Unknown posting id: {pid}"}], "isError": True})
        return ok(mid, {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}],
                        "structuredContent": out, "isError": False})
    return err(mid, -32601, f"Method not found: {method}")


# ------------------------------------------------------------------ transcript + loop
def transcript_path():
    folder = Path(os.environ.get("JS3_TRANSCRIPT_DIR", HERE / "transcripts"))
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return folder / f"{stamp}-{os.getpid()}.jsonl"


def log(f, direction, line):
    f.write(json.dumps({"t": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                        "dir": direction, "line": line}, ensure_ascii=False) + "\n")
    f.flush()


def main():
    with open(transcript_path(), "a", encoding="utf-8") as tf:
        for raw in sys.stdin:
            line = raw.rstrip("\n")
            if not line.strip():
                continue
            log(tf, "in", line)
            try:
                msg = json.loads(line)
            except ValueError:
                reply = err(None, -32700, "Parse error")
            else:
                reply = (err(None, -32600, "Invalid Request: batches are not supported")
                         if isinstance(msg, list) else handle(msg))
            if reply is None:
                continue
            out = json.dumps(reply, ensure_ascii=False)
            log(tf, "out", out)
            sys.stdout.write(out + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
