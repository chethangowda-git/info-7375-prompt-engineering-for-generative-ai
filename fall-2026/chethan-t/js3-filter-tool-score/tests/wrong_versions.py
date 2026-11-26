"""Deliberately wrong implementations, one per guarantee in FILTER.md.

Each test in test_filter.py patches one of these into filter.py and asserts the
guarantee no longer holds — proof that the test would catch that wrong version.
These are standalone (they never call the function they replace).
"""

import json
import re


# W1 — topic words match inside other words ("UI" matches "build").
def count_words_substring(words, text):
    t = (text or "").lower()
    return {w: t.count(w.lower()) for w in words if w.lower() in t}


# W2 — silence counts as support.
_NEGATIVE = ["unable to sponsor", "will not sponsor", "not able to sponsor",
             "no sponsorship", "without sponsorship"]


def label_claim_silence_is_support(claim, text):
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", text or ""):
        if any(p in sentence.lower() for p in _NEGATIVE):
            return {"claim": claim, "label": "contradicted", "quote": sentence.strip(), "say": None}
    return {"claim": claim, "label": "supported", "quote": None, "say": None}  # the bug


# v1.1 support list (still has "able to sponsor") checked BEFORE contradictions,
# so "not able to sponsor" reads as support.
_SUPPORT_V11 = ["will sponsor", "visa sponsorship is available", "visa sponsorship available",
                "sponsorship is available", "we sponsor visas", "able to sponsor",
                "offer visa sponsorship", "provide visa sponsorship"]


def _has(phrase, s):
    return re.search(r"(?<![A-Za-z0-9_])" + r"\s+".join(map(re.escape, phrase.split())) + r"(?![A-Za-z0-9_])",
                     s, re.IGNORECASE) is not None


def label_claim_support_first(claim, text):
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text or "") if s.strip()]
    for s in sents:
        if any(_has(p, s) for p in _SUPPORT_V11):
            return {"claim": claim, "label": "supported", "quote": s, "say": None}
    for s in sents:
        if any(_has(p, s) for p in _NEGATIVE):
            return {"claim": claim, "label": "contradicted", "quote": s, "say": None}
    return {"claim": claim, "label": "insufficient", "quote": None, "say": "I cannot tell"}


# v1.1 Lever mapping — additionalPlain left out, so a check-5 phrase there is missed.
def normalize_lever_without_additional(job, platform, board):
    import filter as flt  # strip_html only; this never calls normalize
    parts = [job.get("descriptionPlain") or ""]
    for lst in job.get("lists") or []:
        parts += [lst.get("text") or "", flt.strip_html(lst.get("content"))]
    description = "\n".join(p.strip() for p in parts if p and p.strip())
    location = (job.get("categories") or {}).get("location")
    return {"id": str(job.get("id")), "board": board, "title": job.get("text") or "",
            "url": job.get("hostedUrl"), "location": (location or "").strip() or None,
            "description": description or None}


# FILTER.md v1.2 check-5 phrases — before "not eligible for (visa) sponsorship" was added.
AUTH_PHRASES_V12 = ["unable to sponsor", "will not sponsor", "not able to sponsor", "no sponsorship",
                    "without sponsorship", "U.S. citizen", "US citizenship", "security clearance"]


# FILTER.md v1.3 topic words: bare "REST", which matches the word "rest".
TOPIC_WORDS_V13 = ["Angular", "TypeScript", "JavaScript", "React", "frontend", "Node.js", "Python",
                   "FastAPI", "PostgreSQL", "REST", "UI"]


# W3 — ranking counts every repeat of a topic word.
def topic_score_counts_repeats(result):
    return sum(result["topic_counts"].values())


# Missing description/location is not routed to the cannot-tell list.
def missing_fields_ignored(posting):
    return []


# A board that fails to load is treated as "0 postings" instead of "not collected".
def load_board_failure_as_empty(path, board):
    try:
        with open(path, encoding="utf-8") as f:
            body = json.load(f)["attempts"][-1].get("body")
    except Exception:
        return [], None
    if isinstance(body, dict):
        return body.get("jobs") or [], None
    return (body if isinstance(body, list) else []), None


# HTML is not stripped before matching.
def strip_html_noop(s):
    return s
