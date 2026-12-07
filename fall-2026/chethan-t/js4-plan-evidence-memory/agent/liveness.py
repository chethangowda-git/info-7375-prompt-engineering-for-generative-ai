"""Liveness of ONE posting through its board API (PLAN.md v1.1, X1).

The posting URLs (www.hubspot.com, jobs.lever.co) are off the allow-list, so the
check asks the board API for the posting by id, on the hosts already allowed.

Rules follow the Reallocation Engine's scripts/ats/liveness-core.mjs:
  HTTP 404 / 410                          -> gone   (its "http_gone")
  HTTP 200, same id, has a title, and the
    text does not say it is closed        -> live
  text says closed (its HARD_EXPIRED list) -> cannot_tell (a 200 that says closed is ambiguous)
  anything else (3xx refused, 429, 5xx,
    timeout, other id, no title)          -> cannot_tell
Absence from a board list is never "gone" (PLAN.md section 10).
"""

import re

API = {"greenhouse": "https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{id}",
       "lever": "https://api.lever.co/v0/postings/{board}/{id}"}

# Ported from scripts/ats/liveness-core.mjs HARD_EXPIRED_PATTERNS (English ones).
CLOSED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in [
    r"job (is )?no longer available", r"job.*no longer open", r"position has been filled",
    r"this job has expired", r"job posting has expired", r"no longer accepting applications",
    r"this (position|role|job) (is )?no longer", r"this job (listing )?is closed", r"job (listing )?not found",
    r"applications?\s+(?:(?:have|are|is)\s+)?closed"]]


def api_url(platform, board, pid):
    return API[platform].format(board=board, id=pid)


def _title_and_text(platform, body):
    if platform == "greenhouse":
        return body.get("title"), body.get("content") or ""
    return body.get("text"), " ".join(str(body.get(k) or "") for k in ("descriptionPlain", "additionalPlain"))


def classify(platform, requested_id, status=None, body=None, error=None):
    if error:
        return {"result": "cannot_tell", "reason": f"no response: {error}", "http_status": None}
    if status in (404, 410):
        return {"result": "gone", "reason": f"HTTP {status} for this posting id", "http_status": status}
    if status != 200:
        kind = "redirect refused" if status and 300 <= status < 400 else "not a definite answer"
        return {"result": "cannot_tell", "reason": f"HTTP {status} ({kind})", "http_status": status}
    if not isinstance(body, dict) or str(body.get("id")) != str(requested_id):
        got = body.get("id") if isinstance(body, dict) else None
        return {"result": "cannot_tell", "reason": f"HTTP 200 but id is {got!r}, not {requested_id!r}", "http_status": 200}
    title, text = _title_and_text(platform, body)
    if not title:
        return {"result": "cannot_tell", "reason": "HTTP 200 but no title", "http_status": 200}
    for p in CLOSED_PATTERNS:
        m = p.search(text)
        if m:
            return {"result": "cannot_tell", "reason": f"HTTP 200 but the text says closed: {m.group(0)!r}",
                    "http_status": 200}
    return {"result": "live", "reason": "HTTP 200, same id, has a title", "http_status": 200}
