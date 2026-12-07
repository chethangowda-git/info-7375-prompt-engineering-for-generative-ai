"""Board list responses and the 2 -> 3 handoff (PLAN.md section 3; v1.1 "Handoffs"; section 10).

Board status, one of:
  collected      HTTP 200, a posting list, and (Greenhouse) count == meta.total
  partial        HTTP 200, but fewer postings than the board's own meta.total
  not_confirmed  HTTP 200 with an EMPTY list: never read as "every posting is gone"
  not_collected  error, non-200, or a body that is not a posting list
"""

ID_TITLE_URL = {"greenhouse": ("id", "title", "absolute_url"), "lever": ("id", "text", "hostedUrl")}


def jobs_from_body(platform, body):
    if platform == "greenhouse" and isinstance(body, dict) and isinstance(body.get("jobs"), list):
        return body["jobs"]
    if platform == "lever" and isinstance(body, list):
        return body
    return None


def reported_total(platform, body):
    if platform == "greenhouse" and isinstance(body, dict):
        total = (body.get("meta") or {}).get("total")
        return total if isinstance(total, int) else None
    return None                                   # the Lever list gives no total


def board_status(platform, attempt):
    if "error" in attempt:
        return {"status": "not_collected", "reason": attempt["error"], "count": None, "total": None, "jobs": []}
    code = attempt.get("status_code")
    if code != 200:
        return {"status": "not_collected", "reason": f"HTTP {code}", "count": None, "total": None, "jobs": []}
    jobs = jobs_from_body(platform, attempt.get("body"))
    if jobs is None:
        return {"status": "not_collected", "reason": "unexpected response body", "count": None, "total": None, "jobs": []}
    total = reported_total(platform, attempt.get("body"))
    if not jobs:
        return {"status": "not_confirmed", "reason": "HTTP 200 with no postings: not confirmed, not gone",
                "count": 0, "total": total, "jobs": []}
    if total is not None and len(jobs) < total:
        return {"status": "partial", "reason": f"{len(jobs)} postings but the board reports {total}",
                "count": len(jobs), "total": total, "jobs": jobs}
    return {"status": "collected", "reason": None, "count": len(jobs), "total": total, "jobs": jobs}


def posting_problems(platform, jobs):
    """Edge 2 -> 3: every posting has an id, a title, and a URL; ids are unique."""
    fid, ftitle, furl = ID_TITLE_URL[platform]
    problems, seen = [], set()
    for j in jobs:
        pid = j.get(fid)
        if pid in (None, ""):
            problems.append("a posting has no id")
            continue
        if pid in seen:
            problems.append(f"duplicate id {pid}")
        seen.add(pid)
        for field in (ftitle, furl):
            if not j.get(field):
                problems.append(f"posting {pid}: missing {field if field != ftitle else 'title'}")
    return problems
