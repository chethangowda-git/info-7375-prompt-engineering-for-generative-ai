"""The claims the agent makes about each posting (the left column of evidence/MATRIX.md).

Each claim names its producer, so the matching check (checks.py) can be shown to
use a different source or a different rule.
"""

import re

from . import js3

flt = js3.filter_module()

PAY_WORD = re.compile(r"\b(salary|salaries|pay|compensation)\b", re.IGNORECASE)
AMOUNT = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?\s?([kKmMbB])?(?![A-Za-z0-9])")
HOUR = re.compile(r"\b(hour|hourly|hr)\b", re.IGNORECASE)
YEAR = re.compile(r"\b(year|yearly|annual|annually|yr|per annum)\b", re.IGNORECASE)
NEAR = 200   # characters between a pay word and a $ amount (hand-set)


def amounts(text):
    """Every $ amount in text as (value, start, end). $5B / $3M (revenue, funding) are skipped."""
    out = []
    for m in AMOUNT.finditer(text or ""):
        suffix = (m.group(2) or "").lower()
        if suffix in ("m", "b"):
            continue
        v = int(m.group(1).replace(",", "")) * (1000 if suffix == "k" else 1)
        out.append((v, m.start(), m.end()))
    return out


CURRENCY = [(re.compile(r"\bCAD\b|\bCA\$|\bC\$"), "CAD"), (re.compile(r"\bAUD\b|\bA\$|\bAU\$"), "AUD"),
            (re.compile(r"\bSGD\b|\bS\$"), "SGD"), (re.compile(r"\bNZD\b|\bNZ\$"), "NZD"),
            (re.compile(r"\bUSD\b|\bUS\$"), "USD")]


def _currency(s):
    for rx, code in CURRENCY:
        if rx.search(s):
            return code
    return "USD (assumed)"          # a bare $ with no currency code


def _interval(s):
    if HOUR.search(s):
        return "hour"
    if YEAR.search(s):
        return "year"
    return "unknown"


def pay_claim(platform, job, description):
    """v1.1 Pay: Lever salaryRange if present; else a $ amount near salary/pay/compensation; else cannot tell."""
    sr = (job or {}).get("salaryRange") if platform == "lever" else None
    if isinstance(sr, dict) and isinstance(sr.get("min"), (int, float)):
        interval = "year" if "year" in str(sr.get("interval")) else ("hour" if "hour" in str(sr.get("interval")) else "unknown")
        return {"claim": "pay", "producer": "Lever salaryRange field", "source": "lever salaryRange",
                "value": {"min": sr["min"], "max": sr.get("max"), "currency": sr.get("currency"), "interval": interval},
                "quote": None}
    text = description or ""
    words = [m.start() for m in PAY_WORD.finditer(text)]
    near = [a for a in amounts(text) if any(abs(a[1] - w) <= NEAR for w in words)]
    if not near:
        return {"claim": "pay", "producer": "$ amount within 200 chars of salary/pay/compensation",
                "source": "text", "value": "cannot tell", "quote": None}
    for s in flt.sentences(text):
        found = [a[0] for a in amounts(s)]
        if found and any(str(f"{v:,}") in s or str(v) in s for v, _, _ in near):
            start = text.find(s)
            after = text[start: start + len(s) + 80] if start >= 0 else s
            return {"claim": "pay", "producer": "$ amount within 200 chars of salary/pay/compensation",
                    "source": "text", "quote": s,
                    "value": {"min": min(found), "max": max(found), "currency": _currency(s), "interval": _interval(after)}}
    v = near[0][0]
    return {"claim": "pay", "producer": "$ amount within 200 chars of salary/pay/compensation", "source": "text",
            "quote": text[near[0][1]:near[0][2]], "value": {"min": v, "max": v, "currency": "USD (assumed)", "interval": "unknown"}}


def sponsorship_claim(fres, description):
    """Producer: FILTER.md check 5 (phrase list). Quote = the sentence holding the matched phrase."""
    c5 = next(c for c in fres["checks"] if c["check"] == 5)
    if c5["result"] == "cannot_tell":
        return {"claim": "work_authorization", "producer": "FILTER.md check 5", "value": "cannot tell",
                "matched": [], "quote": None}
    if c5["result"] == "fail":
        quote = next((s for s in flt.sentences(description) if flt.find_words(c5["matched"], s)), None)
        return {"claim": "work_authorization", "producer": "FILTER.md check 5", "value": "excludes sponsorship",
                "matched": c5["matched"], "quote": quote}
    return {"claim": "work_authorization", "producer": "FILTER.md check 5", "value": "no exclusion found",
            "matched": [], "quote": None}


def location_claim(fres, location):
    """Producer: FILTER.md check 4 on the board's main location field."""
    c4 = next(c for c in fres["checks"] if c["check"] == 4)
    value = {"pass": "US", "fail": "not US"}.get(c4["result"], "cannot tell")
    return {"claim": "location", "producer": "FILTER.md check 4 on the main location field", "value": value,
            "quote": location}


def new_claim(key, memory_doc):
    """Producer: lookup of (platform, board, id) in the memory version that was read."""
    return {"claim": "new", "producer": "memory lookup by (platform, board, id)",
            "value": key not in memory_doc.get("postings", {})}


def live_claim(list_url, fetched_at):
    return {"claim": "live", "producer": "listed on the board list", "value": True,
            "quote": f"listed in {list_url} at {fetched_at}"}
