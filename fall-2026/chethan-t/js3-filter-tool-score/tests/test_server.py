"""Tests for server/server.py: spawn it, speak JSON-RPC over stdio, check replies and transcript."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SERVER = Path(__file__).resolve().parent.parent / "server" / "server.py"


def session(lines, tmp_path, env_extra=None):
    """Send raw lines, close stdin, return (replies, transcript records)."""
    env = {**os.environ, "JS3_TRANSCRIPT_DIR": str(tmp_path), **(env_extra or {})}
    proc = subprocess.run([sys.executable, str(SERVER)], input="".join(l + "\n" for l in lines),
                          capture_output=True, text=True, env=env, timeout=30)
    replies = [json.loads(l) for l in proc.stdout.splitlines() if l.strip()]
    files = list(tmp_path.glob("*.jsonl"))
    assert len(files) == 1
    records = [json.loads(l) for l in files[0].read_text(encoding="utf-8").splitlines()]
    return replies, records, proc


def req(mid, method, params=None):
    m = {"jsonrpc": "2.0", "id": mid, "method": method}
    if params is not None:
        m["params"] = params
    return json.dumps(m)


INIT = req(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                             "clientInfo": {"name": "pytest", "version": "0"}})
INITIALIZED = json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"})


def test_handshake_list_and_call(tmp_path):
    replies, records, proc = session([INIT, INITIALIZED, req(2, "tools/list"),
                                      req(3, "tools/call", {"name": "score_posting", "arguments": {"posting_id": "8208410"}})],
                                     tmp_path)
    assert [r["id"] for r in replies] == [1, 2, 3]            # the notification got no reply
    init = replies[0]["result"]
    assert init["protocolVersion"] == "2025-06-18"
    assert init["capabilities"] == {"tools": {"listChanged": False}}
    assert init["serverInfo"]["name"] == "js3-score"
    tools = replies[1]["result"]["tools"]
    assert [t["name"] for t in tools] == ["score_posting"]
    assert tools[0]["inputSchema"]["required"] == ["posting_id"]
    res = replies[2]["result"]
    assert res["isError"] is False
    out = res["structuredContent"]
    assert json.loads(res["content"][0]["text"]) == out
    assert out["verdict"] == "rejected"
    assert [c["check"] for c in out["failed_checks"]] == [1, 3]
    assert out["matched_words"]["6 topic"] == ["Node.js", "Python", "REST APIs", "RESTful"]  # FILTER.md v1.4
    assert out["score"]["run"] == "B0" and isinstance(out["score"]["composite"], float)
    assert proc.stderr == ""


def test_unscored_posting_has_null_score_and_says_why(tmp_path):
    replies, _, _ = session([INIT, req(2, "tools/call", {"name": "score_posting",
                                                         "arguments": {"posting_id": "006928a3-9a6d-49a3-be4f-46d77f0bb302"}})], tmp_path)
    out = replies[1]["result"]["structuredContent"]
    assert out["score"] is None and "not scored" in out["score_note"]
    assert [c["check"] for c in out["failed_checks"]] == [1, 5]


def test_unknown_posting_is_a_tool_error_not_a_protocol_error(tmp_path):
    replies, _, _ = session([INIT, req(2, "tools/call", {"name": "score_posting", "arguments": {"posting_id": "nope"}})], tmp_path)
    assert replies[1]["result"]["isError"] is True
    assert "Unknown posting id" in replies[1]["result"]["content"][0]["text"]


def test_unknown_tool_is_a_protocol_error(tmp_path):
    # MCP 2025-11-25, Tools > Error Handling: unknown tools are protocol errors.
    replies, _, _ = session([INIT, req(2, "tools/call", {"name": "delete_everything", "arguments": {}})], tmp_path)
    assert replies[1]["error"]["code"] == -32602


@pytest.mark.parametrize("args", [
    {},                                        # missing id
    {"posting_id": 8208410},                   # wrong type
    {"posting_id": "8208410", "x": 1},         # extra argument
])
def test_bad_arguments_are_tool_errors_not_protocol_errors(tmp_path, args):
    # MCP 2025-11-25, Tools > Error Handling: input validation errors are tool execution
    # errors, reported in the result with isError: true, so the model can self-correct.
    replies, _, _ = session([INIT, req(2, "tools/call", {"name": "score_posting", "arguments": args})], tmp_path)
    assert "error" not in replies[1]
    assert replies[1]["result"]["isError"] is True
    assert "Invalid arguments" in replies[1]["result"]["content"][0]["text"]


def test_protocol_errors(tmp_path):
    replies, _, _ = session(["{not json", req(5, "resources/list"), json.dumps([json.loads(INIT)]),
                             json.dumps({"id": 6, "method": "ping"}), req(7, "ping")], tmp_path)
    assert replies[0]["error"]["code"] == -32700 and replies[0]["id"] is None
    assert replies[1]["error"]["code"] == -32601 and replies[1]["id"] == 5
    assert replies[2]["error"]["code"] == -32600            # batches refused
    assert replies[3]["error"]["code"] == -32600            # missing "jsonrpc": "2.0"
    assert replies[4] == {"jsonrpc": "2.0", "id": 7, "result": {}}


def test_unsupported_protocol_version_gets_servers_newest(tmp_path):
    replies, _, _ = session([req(1, "initialize", {"protocolVersion": "1999-01-01"})], tmp_path)
    assert replies[0]["result"]["protocolVersion"] == "2025-11-25"


def test_transcript_logs_every_line_both_directions_unedited(tmp_path):
    lines = [INIT, INITIALIZED, req(2, "tools/list")]
    replies, records, proc = session(lines, tmp_path)
    assert [r["line"] for r in records if r["dir"] == "in"] == lines
    assert [r["line"] for r in records if r["dir"] == "out"] == proc.stdout.splitlines()
    assert [r["dir"] for r in records] == ["in", "out", "in", "in", "out"]
