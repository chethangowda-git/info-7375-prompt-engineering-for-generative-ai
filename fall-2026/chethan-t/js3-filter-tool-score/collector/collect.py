"""`python -m collector.collect` — fetch every board in config/boards.json once.

Reuses JS2's fetcher unchanged (collector/fetch.py: host allow-list, GET only,
no redirects, 10 MB cap) and JS2's raw-file format, so filter.py reads JS2 and
JS3 collections the same way:

  jobs/raw/<board>-<YYYYMMDDTHHMMSSZ>.json =
    {"board", "url", "run_at", "attempts": [{"fetched_at", "status_code", "body"}
                                            | {"fetched_at", "error"}]}

One attempt per board, no retries (JS2's retry loop and seen-ID state are not
needed here: JS3 filters the whole board, not just new postings). A board that
errors or returns non-200 still gets a raw file; filter.py reports it as
"<board> not collected". Exit code: 0 all boards 200, 1 at least one failed.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import fetch, policy

ROOT = Path(policy.ROOT)
TIMEOUT_S = 30


def collect(boards, fetcher, now):
    started = now()
    stamp = started.strftime("%Y%m%dT%H%M%SZ")
    run_at = started.isoformat(timespec="seconds")
    out = ROOT / "jobs" / "raw"
    policy.check_write(out)
    out.mkdir(parents=True, exist_ok=True)
    ok = True
    for b in boards:
        rec = {"fetched_at": now().isoformat(timespec="seconds")}
        try:
            code, body = fetcher(b["url"], timeout=TIMEOUT_S)
            rec.update({"status_code": code, "body": body})
            ok = ok and code == 200
        except Exception as e:  # PermissionError, TimeoutError, OSError, ValueError
            rec["error"] = f"{type(e).__name__}: {e}"
            ok = False
        path = out / f"{b['name']}-{stamp}.json"
        policy.check_write(path)
        with open(path, "x", encoding="utf-8") as f:  # never overwrite an earlier collection
            json.dump({"board": b["name"], "url": b["url"], "run_at": run_at,
                       "attempts": [rec]}, f, indent=2, ensure_ascii=False)
            f.write("\n")
        n = len(_jobs(rec.get("body"))) if rec.get("status_code") == 200 else None
        status = rec.get("status_code", rec.get("error"))
        print(f"{b['name']:<20} {status!s:<10} postings: {n if n is not None else '-'}  -> {path.relative_to(ROOT)}")
    return 0 if ok else 1


def _jobs(body):
    if isinstance(body, dict):
        return body.get("jobs") or []
    return body if isinstance(body, list) else []


def main():
    policy.check_read(ROOT / "config" / "boards.json")
    boards = json.loads((ROOT / "config" / "boards.json").read_text(encoding="utf-8"))
    return collect(boards, fetch.http_fetch, lambda: datetime.now(timezone.utc))


if __name__ == "__main__":
    sys.exit(main())
