"""One remembered posting. Every fact carries where it came from: board, URL, fetch time (#21).

record = {
  "key", "platform", "board", "id",
  "first_seen": {"run", "board", "url", "fetched_at"},
  "facts": {
    "title" | "location" | "posting_url" : {"value", "board", "url": <list URL>, "fetched_at"},
    "listed":  {"value": True | False | None, "note"?, "board", "url": <list URL>, "fetched_at"},
    "verdict": {"value", "failed_checks", "filter_version", "board", "url": <list URL>, "fetched_at"},
    "status":  {"value": live | gone | cannot_tell, "reason", "http_status", "board", "url": <API URL>, "fetched_at"},
  },
  "history": [{"run", "listed", "status", "at"}],   # one entry per status check
}
Posting text (title, location) is stored as a JSON string value and never interpreted.
"""

import copy

PROVENANCE = ("board", "url", "fetched_at")


def _fact(value, board, url, fetched_at, **extra):
    return {"value": value, "board": board, "url": url, "fetched_at": fetched_at, **extra}


def build(*, platform, board, posting, fres, list_url, fetched_at, run_id, prev):
    rec = copy.deepcopy(prev) if prev else {
        "key": f"{platform}:{board}:{posting['id']}", "platform": platform, "board": board, "id": posting["id"],
        "first_seen": {"run": run_id, "board": board, "url": list_url, "fetched_at": fetched_at},
        "facts": {}, "history": []}
    f = rec["facts"]
    f["title"] = _fact(posting.get("title"), board, list_url, fetched_at)
    f["location"] = _fact(posting.get("location"), board, list_url, fetched_at)
    f["posting_url"] = _fact(posting.get("url"), board, list_url, fetched_at)
    f["listed"] = _fact(True, board, list_url, fetched_at)
    f["verdict"] = _fact(fres["verdict"], board, list_url, fetched_at, failed_checks=fres["failed_checks"],
                         filter_version=fres.get("filter_version"))
    return rec


def mark_not_listed(rec, *, board_status, list_url, fetched_at, run_id):
    """The posting was not in today's list. That alone never makes it gone (PLAN.md section 10)."""
    if board_status in ("collected",):
        rec["facts"]["listed"] = _fact(False, rec["board"], list_url, fetched_at)
    else:
        rec["facts"]["listed"] = _fact(None, rec["board"], list_url, fetched_at,
                                       note=f"board {board_status}: cannot say whether it was listed")
    return rec


def set_status(rec, result, *, api_url, checked_at, run_id):
    rec["facts"]["status"] = _fact(result["result"], rec["board"], api_url, checked_at,
                                   reason=result.get("reason"), http_status=result.get("http_status"))
    rec.setdefault("history", []).append({"run": run_id, "at": checked_at, "status": result["result"],
                                          "listed": rec["facts"].get("listed", {}).get("value")})
    return rec


def missing_provenance(rec):
    out = []
    for name, fact in rec.get("facts", {}).items():
        for field in PROVENANCE:
            if not fact.get(field):
                out.append(f"{name}: {field}")
    return out
