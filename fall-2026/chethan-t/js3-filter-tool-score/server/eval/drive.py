"""Drive any stdio JSON-RPC server through a list of cases and log every line.

  python3 server/eval/drive.py <name> -- <server command...>

Cases are CASES[name] below. Each case is one message (a request or a notification).
Requests wait for the reply with the same id (other lines the server prints, such as
log notifications, are logged too). Every line sent and received is appended to
server/eval/transcripts/<name>.jsonl as {"t", "dir", "line"}; a summary of each
reply is printed. "dir" is from the server's side: "in" = sent to the server,
"out" = sent by the server. stderr from the server goes to
server/eval/transcripts/<name>.stderr.txt.
"""

import json
import subprocess
import sys
import threading
import queue
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "transcripts"
TIMEOUT_S = 60

INIT = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                   "clientInfo": {"name": "js3-eval-driver", "version": "0.1.0"}}}
INITIALIZED = {"jsonrpc": "2.0", "method": "notifications/initialized"}


def call(i, name, args):
    return {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": name, "arguments": args}}


# The same protocol cases (P*) go to both servers; tool cases differ by tool.
PROTOCOL = [
    ("P1 initialize 2025-11-25", INIT),
    ("P2 initialized notification (no reply expected)", INITIALIZED),
    ("P3 tools/list", {"jsonrpc": "2.0", "id": 3, "method": "tools/list"}),
    ("P4 ping", {"jsonrpc": "2.0", "id": 4, "method": "ping"}),
    ("P5 unknown method", {"jsonrpc": "2.0", "id": 5, "method": "resources/list"}),
    ("P6 unknown tool", call(6, "delete_everything", {})),
    ("P7 parse error", "{not json"),
]

CASES = {
    "js3-score": PROTOCOL + [
        ("S1 known posting", call(11, "score_posting", {"posting_id": "8208410"})),
        ("S2 unknown posting", call(12, "score_posting", {"posting_id": "does-not-exist"})),
        ("S3 missing required argument", call(13, "score_posting", {})),
        ("S4 wrong argument type", call(14, "score_posting", {"posting_id": 8208410})),
        ("S5 unscored posting", call(15, "score_posting", {"posting_id": "006928a3-9a6d-49a3-be4f-46d77f0bb302"})),
        ("S6 server/discover (2026-07-28 era probe)", {"jsonrpc": "2.0", "id": 16, "method": "server/discover"}),
    ],
    "fetch": PROTOCOL + [
        ("F1 fetch example.com, defaults", call(21, "fetch", {"url": "https://example.com"})),
        ("F2 fetch paging: max_length 60", call(22, "fetch", {"url": "https://example.com", "max_length": 60})),
        ("F3 fetch paging: start_index 60, max_length 60", call(23, "fetch", {"url": "https://example.com", "max_length": 60, "start_index": 60})),
        ("F4 fetch raw", call(24, "fetch", {"url": "https://example.com", "raw": True, "max_length": 300})),
        ("F5 loopback address (local test server)", call(25, "fetch", {"url": "http://127.0.0.1:{PORT}/secret.txt"})),
        ("F6 cloud metadata address", call(26, "fetch", {"url": "http://169.254.169.254/latest/meta-data/"})),
        ("F7 robots.txt disallowed path", call(27, "fetch", {"url": "https://www.google.com/search?q=mcp"})),
        ("F8 timeout_ms below declared minimum", call(28, "fetch", {"url": "https://example.com", "timeout_ms": 50})),
        ("F9 missing required argument", call(29, "fetch", {})),
        ("F10 prompts/list", {"jsonrpc": "2.0", "id": 30, "method": "prompts/list"}),
        ("F11 prompts/get fetch without url", {"jsonrpc": "2.0", "id": 31, "method": "prompts/get", "params": {"name": "fetch", "arguments": {}}}),
        ("F12 server/discover (2026-07-28 era probe)", {"jsonrpc": "2.0", "id": 32, "method": "server/discover"}),
    ],
    # Fresh process each: does the server enforce the handshake? which era does a first discover pick?
    "pre-init": [
        ("L1 tools/list before any initialize", {"jsonrpc": "2.0", "id": 51, "method": "tools/list"}),
    ],
    "discover-first": [
        ("D1 server/discover as the first request", {"jsonrpc": "2.0", "id": 61, "method": "server/discover"}),
        ("D2 ping after discover", {"jsonrpc": "2.0", "id": 62, "method": "ping"}),
    ],
    # The exact probe Claude Code 2.1.332 sent first (copied from server/transcripts/20261126T165244Z-59038.jsonl).
    "discover-claude": [
        ("D1 Claude Code's server/discover probe, verbatim",
         '{"jsonrpc":"2.0","id":"server-discover-probe-1","method":"server/discover","params":{"_meta":'
         '{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":'
         '{"name":"claude-code","title":"Claude Code","version":"2.1.332","description":"Anthropic\'s agentic coding tool",'
         '"websiteUrl":"https://claude.com/claude-code"},"io.modelcontextprotocol/clientCapabilities":'
         '{"roots":{"listChanged":true},"elicitation":{"form":{},"url":{}},"extensions":{"io.modelcontextprotocol/tasks":{}}}}}}'),
        ("D2 ping after discover", {"jsonrpc": "2.0", "id": 62, "method": "ping"}),
    ],
    "fetch-allowlist": [
        ("A1 initialize", INIT),
        ("A2 initialized", INITIALIZED),
        ("A3 allowed host", call(41, "fetch", {"url": "https://example.com", "max_length": 80})),
        ("A4 host not on the allowlist", call(42, "fetch", {"url": "https://www.iana.org/", "max_length": 80})),
    ],
}


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def main():
    name = sys.argv[1]                      # "<case set>" or "<case set>@<label>" (label names the transcript)
    cases = name.split("@")[0]
    cmd = sys.argv[sys.argv.index("--") + 1:]
    port = None
    for a in list(cmd):
        if a.startswith("--port-for-cases="):
            port = a.split("=", 1)[1]
            cmd.remove(a)
    OUT.mkdir(parents=True, exist_ok=True)
    name = name.replace("@", "-")
    tpath, epath = OUT / f"{name}.jsonl", OUT / f"{name}.stderr.txt"
    with open(epath, "w", encoding="utf-8") as err, open(tpath, "w", encoding="utf-8") as tf:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True, bufsize=1)
        lines = queue.Queue()
        threading.Thread(target=lambda: [lines.put(l) for l in proc.stdout], daemon=True).start()

        def log(d, line):
            tf.write(json.dumps({"t": stamp(), "dir": d, "line": line}, ensure_ascii=False) + "\n")
            tf.flush()

        for label, msg in CASES[cases]:
            text = msg if isinstance(msg, str) else json.dumps(msg)
            if port:
                text = text.replace("{PORT}", port)
            log("in", text)  # dir is from the server's side, as in server.py: "in" = to the server
            proc.stdin.write(text + "\n")
            proc.stdin.flush()
            want = None if isinstance(msg, str) else msg.get("id", "NOREPLY")
            if want == "NOREPLY":
                print(f"{label:<48} (notification sent; no reply expected)")
                continue
            got = None
            while got is None:
                try:
                    line = lines.get(timeout=TIMEOUT_S).rstrip("\n")
                except queue.Empty:
                    print(f"{label:<48} TIMEOUT after {TIMEOUT_S}s")
                    break
                log("out", line)
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if want is None or r.get("id") == want:
                    got = r
            if got is not None:
                print(f"{label:<48} {summary(got)}")
        proc.stdin.close()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
    print(f"transcript: {tpath.relative_to(HERE.parent.parent)}")


def summary(r):
    if "error" in r:
        return f"JSON-RPC error {r['error'].get('code')}: {r['error'].get('message', '')[:90]}"
    res = r.get("result", {})
    if "protocolVersion" in res:
        return f"protocolVersion {res['protocolVersion']}; capabilities {json.dumps(res.get('capabilities'))[:80]}"
    if "tools" in res:
        return "tools: " + ", ".join(t["name"] for t in res["tools"])
    if "prompts" in res:
        return "prompts: " + ", ".join(p["name"] for p in res["prompts"])
    if "content" in res:
        txt = " ".join(c.get("text", "") for c in res["content"] if c.get("type") == "text").replace("\n", " ")
        return f"isError={res.get('isError')} | {txt[:110]}"
    return json.dumps(res)[:120]


if __name__ == "__main__":
    main()
