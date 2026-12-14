"""The checks (the right-hand columns of evidence/MATRIX.md). Each returns
{"result": pass | fail | cannot_tell, "reason": str, "evidence": str | None}.
A check uses a different source or a different rule from the claim's producer.
"""

import re
from datetime import datetime, timezone

from . import claims as C
from . import js3

flt = js3.filter_module()

SALARY_YEAR = (20_000, 1_000_000)     # hand-set plausible annual salary range, USD
SALARY_HOUR = (10, 500)               # hand-set plausible hourly range, USD
MENTION = re.compile(r"\b(sponsor\w*|visa\w*|work authori[sz]\w*|authori[sz]ed to work|citizen\w*|"
                     r"clearance|green card|permanent resident\w*)\b", re.IGNORECASE)
US_OFFICE = re.compile(r"\b(USA|United States|U\.S\.A?\.?)\b|,\s*US\b")


def _r(result, reason, evidence=None):
    return {"result": result, "reason": reason, "evidence": evidence}


# ------------------------------------------------------------------ quotes (#18)
def check_quote(quote, source_text):
    if quote is None:
        return _r("cannot_tell", "no quote to check")
    if quote in (source_text or ""):
        return _r("pass", "quote is an exact substring of the stored posting text", quote)
    return _r("fail", "quote is NOT in the stored posting text", quote)


# ------------------------------------------------------------------ pay (#13)
def check_pay(claim, platform, job, source_text):
    v = claim["value"]
    if v == "cannot tell":
        return _r("cannot_tell", "no pay claim made")
    if claim["source"] == "lever salaryRange":
        near_text = C.amounts(source_text)
        if not near_text:
            return _r("cannot_tell", "structured salaryRange only; the posting text states no $ amount")
        nums = {a[0] for a in near_text}
        if v["min"] in nums and v.get("max") in nums:
            return _r("pass", "the posting text states the same min and max as salaryRange",
                      f"text amounts {sorted(nums)}")
        return _r("fail", "the posting text states different $ amounts from salaryRange",
                  f"salaryRange {v['min']}-{v.get('max')}; text amounts {sorted(nums)}")
    q = check_quote(claim["quote"], source_text)
    if q["result"] != "pass":
        return q
    if not str(v.get("currency", "")).startswith("USD"):
        return _r("cannot_tell", f"pay is in {v.get('currency')}; this check's plausible range is USD only", claim["quote"])
    lo, hi = v["min"], v["max"]
    rng = SALARY_HOUR if v["interval"] == "hour" else SALARY_YEAR
    if v["interval"] == "unknown" and hi < SALARY_YEAR[0] and lo >= SALARY_HOUR[0] and hi <= SALARY_HOUR[1]:
        rng = SALARY_HOUR
    if rng[0] <= lo <= hi <= rng[1]:
        return _r("pass", f"${lo:,}-${hi:,} per {v['interval']} is a plausible salary", claim["quote"])
    return _r("fail", f"not salary-like: ${lo:,}-${hi:,} per {v['interval']} is outside "
                      f"${rng[0]:,}-${rng[1]:,} (a stipend, bonus or other amount?)", claim["quote"])


# ------------------------------------------------------------------ work authorization (#12, in part)
def check_sponsorship(claim, source_text):
    v = claim["value"]
    if v == "cannot tell":
        return _r("cannot_tell", "no description: check 5 could not run")
    if v == "excludes sponsorship":
        return check_quote(claim["quote"], source_text)
    hits = [s for s in flt.sentences(source_text) if MENTION.search(s)]
    if hits:
        return _r("cannot_tell", "check 5 found no exclusion phrase, but the text mentions sponsorship/visa/"
                                 "authorization/citizenship: needs a human read", hits[0])
    return _r("pass", "no exclusion phrase and no sponsorship/visa/authorization wording at all")


# ------------------------------------------------------------------ location (a second structured field)
def _second_field(platform, job):
    if platform == "lever":
        c = (job or {}).get("country")
        return (None, None) if not c else (c == "US", f"country={c}")
    offices = [(o.get("location") or o.get("name") or "") for o in (job or {}).get("offices") or []]
    offices = [o for o in offices if o]
    if not offices:
        return None, None
    return any(US_OFFICE.search(o) for o in offices), "offices=" + "; ".join(offices)


def check_location(claim, platform, job):
    is_us, ev = _second_field(platform, job)
    if is_us is None:
        return _r("cannot_tell", "no second location field (Lever country / Greenhouse offices)")
    if claim["value"] == "cannot tell":
        return _r("cannot_tell", f"main field is ambiguous; second field says {'US' if is_us else 'not US'}", ev)
    agree = (claim["value"] == "US") == is_us
    return _r("pass" if agree else "fail",
              "second location field agrees" if agree else "second location field DISAGREES with the main field", ev)


# ------------------------------------------------------------------ new (#11)
def _published(platform, job):
    if platform == "greenhouse":
        s = (job or {}).get("first_published")
        return datetime.fromisoformat(s) if s else None
    ms = (job or {}).get("createdAt")
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc) if isinstance(ms, (int, float)) else None


def check_new(claim, platform, job, prev_collected_at):
    if claim["value"] is False:
        return _r("pass", "already in memory: not claimed new")
    pub = _published(platform, job)
    if prev_collected_at is None:
        return _r("cannot_tell", "no earlier collection of this board in memory (baseline run)",
                  pub.isoformat() if pub else None)
    if pub is None:
        return _r("cannot_tell", "the board gives no publish/create date")
    prev = datetime.fromisoformat(prev_collected_at.replace("Z", "+00:00"))
    if pub < prev:
        return _r("fail", f"published {pub.isoformat()} before the last collection {prev_collected_at}: "
                          "memory should already have it (lost update or missed posting)", pub.isoformat())
    return _r("pass", f"published {pub.isoformat()} after the last collection {prev_collected_at}", pub.isoformat())


# ------------------------------------------------------------------ summary numbers (planted 99 vs 42)
FIELDS = ("postings", "relevant", "rejected", "cannot_tell", "new", "by_board")


def recount(rows):
    by_board = {}
    for r in rows:
        by_board[r["board"]] = by_board.get(r["board"], 0) + 1
    return {"postings": len(rows),
            "relevant": sum(r["verdict"] == "relevant" for r in rows),
            "rejected": sum(r["verdict"] == "rejected" for r in rows),
            "cannot_tell": sum(r["verdict"] == "cannot_tell" for r in rows),
            "new": sum(bool(r.get("new")) for r in rows),
            "by_board": by_board}


def check_summary(summary, rows):
    truth = recount(rows)
    return [{"field": f, "claimed": summary.get(f), "recount": truth[f],
             "result": "pass" if summary.get(f) == truth[f] else "fail"} for f in FIELDS]
