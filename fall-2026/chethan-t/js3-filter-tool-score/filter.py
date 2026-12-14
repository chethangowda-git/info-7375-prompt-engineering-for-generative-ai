"""JS3 filter — implements FILTER.md v1.4 exactly. Tests: tests/test_filter.py.

`python3 filter.py [--raw-dir jobs/raw] [--out results.json]`

For each board in FILTER.md section 3, reads the newest raw file
<raw-dir>/<board>-<YYYYMMDDTHHMMSSZ>.json (JS2/JS3 collector format), maps the
fields per platform, runs all 6 checks on every posting (every check runs, so
every failure is recorded, not just the first), and writes results.json.

Verdicts: "relevant" (all 6 pass), "rejected" (at least one fails),
"cannot_tell" (missing description or location, or "Remote" with no country —
these go to the cannot-tell list for Chethan, whatever the other checks say).

Matching is case-insensitive on whole words: a word must not have a letter,
digit, or underscore directly before or after it. The one exception (v1.4):
"RESTful" is matched case-sensitively (CASE_SENSITIVE_WORDS). HTML is removed from
descriptions before any matching.

Rules that were Claude's interpretations in v1.1 and are written into
FILTER.md v1.2 (approved by Chethan after measuring):
  - check 3 "stated years" parsing (FILTER.md section 1, written rules)
  - check 4 "Remote" with no country (FILTER.md section 1, written rules)
  - the "sponsors visas" support phrases (FILTER.md section 2), minus
    "able to sponsor", which was cut as a false friend
  - Lever description = descriptionPlain + lists + additionalPlain (section 3)

Implementation choices FILTER.md still does not spell out (listed so they can be audited):
  - "sponsors visas" is contradicted by a sentence with one of the check-5
    sponsorship phrases, and contradictions are checked before support.
  - each Lever list contributes its heading and its HTML-stripped content.
"""

import argparse
import hashlib
import html
import json
import re
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILTER_VERSION = "v1.4"

# FILTER.md section 3 — boards and platforms, in report order.
BOARDS = {"atlassp": "greenhouse", "hubspotjobs": "greenhouse", "analyticpartners": "lever"}

# FILTER.md section 1 — word lists, copied verbatim.
ROLE_WORDS = ["software engineer", "software developer", "full stack engineer", "full stack developer",
              "frontend engineer", "frontend developer", "SDE", "SWE"]                      # check 1
SENIORITY_WORDS = ["Staff", "Principal", "Manager", "Director"]                             # check 2
LEVEL_WORDS = ["Senior", "Lead"]                                                            # check 3
US_MARKERS = ["United States", "USA", "U.S."]                                               # check 4
US_STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut",
             "Delaware", "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa",
             "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan",
             "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire",
             "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio", "Oklahoma",
             "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota", "Tennessee",
             "Texas", "Utah", "Vermont", "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming"]
US_STATE_CODES = {"AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID", "IL", "IN",
                  "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV",
                  "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC", "SD", "TN",
                  "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"}
SPONSORSHIP_PHRASES = ["unable to sponsor", "will not sponsor", "not able to sponsor", "no sponsorship",
                       "without sponsorship",
                       "not eligible for visa sponsorship", "not eligible for sponsorship"]  # v1.3 adds the last two
AUTH_PHRASES = ["unable to sponsor", "will not sponsor", "not able to sponsor", "no sponsorship",
                "without sponsorship", "U.S. citizen", "US citizenship", "security clearance",
                "not eligible for visa sponsorship", "not eligible for sponsorship"]             # check 5, FILTER.md order
TOPIC_WORDS = ["Angular", "TypeScript", "JavaScript", "React", "frontend", "Node.js", "Python",
               "FastAPI", "PostgreSQL", "REST API", "REST APIs", "RESTful", "UI"]           # check 6 (v1.4)
CASE_SENSITIVE_WORDS = frozenset({"RESTful"})  # FILTER.md v1.4: the adjective "restful" must not match

CHECK_NAMES = {1: "role", 2: "seniority", 3: "experience", 4: "location", 5: "work authorization", 6: "topic"}

# FILTER.md section 2 — claims the evidence labeler knows about.
CLAIMS = {
    "sponsors visas": {
        "contradict": SPONSORSHIP_PHRASES,  # the check-5 sponsorship phrases
        # FILTER.md v1.2 section 2, verbatim ("able to sponsor" cut: false friend)
        "support": ["will sponsor", "visa sponsorship is available", "visa sponsorship available",
                    "sponsorship is available", "we sponsor visas",
                    "offer visa sponsorship", "provide visa sponsorship"],
    },
}


# ------------------------------------------------------------------ matching
def _pattern(word):
    parts = [re.escape(p) for p in word.split()]
    flags = 0 if word in CASE_SENSITIVE_WORDS else re.IGNORECASE
    return re.compile(r"(?<![A-Za-z0-9_])" + r"\s+".join(parts) + r"(?![A-Za-z0-9_])", flags)


def count_words(words, text):
    """{word: occurrences} for each word that appears as a whole word (case-insensitive)."""
    counts = {}
    for w in words:
        n = len(_pattern(w).findall(text or ""))
        if n:
            counts[w] = n
    return counts


def find_words(words, text):
    """The words (in list order) that appear at least once as whole words."""
    counts = count_words(words, text)
    return [w for w in words if counts.get(w)]


# ------------------------------------------------------------------ HTML
class _Text(HTMLParser):
    BLOCK = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "table", "section"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self._skip:
            self.out.append(data)


def strip_html(s):
    """Greenhouse sends HTML escaped once (&lt;p&gt;), so unescape, then drop tags."""
    if not s:
        return ""
    p = _Text()
    p.feed(html.unescape(s))
    p.close()
    lines = (re.sub(r"[ \t ]+", " ", ln).strip() for ln in "".join(p.out).split("\n"))
    return "\n".join(ln for ln in lines if ln)


# ------------------------------------------------------------------ field mapping (FILTER.md section 3)
def normalize(job, platform, board):
    if platform == "greenhouse":
        title = job.get("title")
        location = (job.get("location") or {}).get("name")
        description = strip_html(job.get("content"))
        url = job.get("absolute_url")
    elif platform == "lever":
        title = job.get("text")
        location = (job.get("categories") or {}).get("location")
        parts = [job.get("descriptionPlain") or ""]
        for lst in job.get("lists") or []:
            parts += [lst.get("text") or "", strip_html(lst.get("content"))]
        parts.append(job.get("additionalPlain") or "")  # FILTER.md v1.2 section 3
        description = "\n".join(p.strip() for p in parts if p and p.strip())
        url = job.get("hostedUrl")
    else:
        raise ValueError(f"unknown platform {platform!r}")
    return {"id": str(job.get("id")), "board": board, "title": title or "", "url": url,
            "location": (location or "").strip() or None,
            "description": (description or "").strip() or None}


def missing_fields(posting):
    reasons = []
    if not posting.get("description"):
        reasons.append("missing description")
    if not posting.get("location"):
        reasons.append("missing location")
    return reasons


# ------------------------------------------------------------------ the checks
_NUM = r"(\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten)"
_YEARS = re.compile(_NUM + r"\s*(?:\+|plus)?\s*(?:(?:-|–|—|to)\s*" + _NUM + r"\s*\+?\s*)?"
                    r"(?:years?|yrs?)(?![A-Za-z])[^.\n]{0,60}?(?<![A-Za-z])experience", re.IGNORECASE)
_WORDNUM = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six",
                                        "seven", "eight", "nine", "ten"])}


def min_years(text):
    found = [int(m.group(1)) if m.group(1).isdigit() else _WORDNUM[m.group(1).lower()]
             for m in _YEARS.finditer(text or "")]
    return min(found) if found else None


def check_location(location):
    loc = location or ""
    matched = find_words(US_MARKERS + US_STATES, loc)
    matched += [f", {c.upper()}" for c in re.findall(r",\s*([A-Za-z]{2})(?![A-Za-z0-9_])", loc)
                if c.upper() in US_STATE_CODES]
    if matched:
        return "pass", matched
    remote = _pattern("Remote")
    if remote.search(loc) and not re.sub(r"[\W_]+", "", remote.sub("", loc)):
        return "cannot_tell", ["Remote"]
    return "fail", []


def _c(n, result, matched, note=None):
    d = {"check": n, "name": CHECK_NAMES[n], "result": result, "matched": matched}
    if note:
        d["note"] = note
    return d


def evaluate(posting):
    title = posting.get("title") or ""
    desc = posting.get("description") or ""
    reasons = missing_fields(posting)  # the one place that decides what is missing
    no_desc = "missing description" in reasons
    no_loc = "missing location" in reasons
    checks = []

    role = find_words(ROLE_WORDS, title)
    checks.append(_c(1, "pass" if role else "fail", role))

    senior = find_words(SENIORITY_WORDS, title)
    checks.append(_c(2, "fail" if senior else "pass", senior))

    level = find_words(LEVEL_WORDS, title)
    if not level:
        checks.append(_c(3, "pass", [], "not a Senior/Lead title"))
    elif no_desc:
        checks.append(_c(3, "cannot_tell", level, "missing description"))
    else:
        yrs = min_years(desc)
        ok = yrs is not None and yrs <= 3
        note = f"smallest stated years: {yrs}" if yrs is not None else "no years of experience stated"
        checks.append(_c(3, "pass" if ok else "fail", level, note))

    if no_loc:
        checks.append(_c(4, "cannot_tell", [], "missing location"))
    else:
        loc_result, loc_matched = check_location(posting.get("location"))
        checks.append(_c(4, loc_result, loc_matched))
        if loc_result == "cannot_tell":
            reasons.append("Remote with no country")

    topic_counts = {} if no_desc else count_words(TOPIC_WORDS, desc)
    if no_desc:
        checks.append(_c(5, "cannot_tell", [], "missing description"))
        checks.append(_c(6, "cannot_tell", [], "missing description"))
    else:
        auth = find_words(AUTH_PHRASES, desc)
        checks.append(_c(5, "fail" if auth else "pass", auth))
        topic = [w for w in TOPIC_WORDS if topic_counts.get(w)]
        checks.append(_c(6, "pass" if topic else "fail", topic))

    failed = [c["check"] for c in checks if c["result"] == "fail"]
    verdict = "cannot_tell" if reasons else ("rejected" if failed else "relevant")

    return {"id": posting["id"], "board": posting["board"], "title": title, "url": posting.get("url"),
            "location": posting.get("location"), "verdict": verdict, "failed_checks": failed,
            "cannot_tell": reasons, "checks": checks, "topic_counts": topic_counts}


# ------------------------------------------------------------------ ranking (W3)
def topic_score(result):
    """Each topic word counts once, however often it repeats (FILTER.md v1.1, W3)."""
    return sum(1 for n in result["topic_counts"].values() if n)


def rank_kept(results):
    kept = [r for r in results if r["verdict"] == "relevant"]
    return sorted(kept, key=topic_score, reverse=True)  # stable: ties keep board order


# ------------------------------------------------------------------ evidence labels (W2)
_SENTENCE_BREAK = re.compile(r"(?<=[.!?])(?<!U\.S\.)\s+|\n+")


def sentences(text):
    return [s.strip() for s in _SENTENCE_BREAK.split(text or "") if s and s.strip()]


def label_claim(claim, text):
    """Label one claim against the posting text only (FILTER.md section 2)."""
    spec = CLAIMS[claim]
    sents = sentences(text)
    for s in sents:
        if find_words(spec["contradict"], s):
            return {"claim": claim, "label": "contradicted", "quote": s, "say": None}
    for s in sents:
        if find_words(spec["support"], s):
            return {"claim": claim, "label": "supported", "quote": s, "say": None}
    return {"claim": claim, "label": "insufficient", "quote": None, "say": "I cannot tell"}


# ------------------------------------------------------------------ loading boards
_STAMP = r"\d{8}T\d{6}Z(?:-\d+)?"


def latest_raw(raw_dir, board):
    rx = re.compile(rf"^{re.escape(board)}-{_STAMP}\.json$")
    files = sorted(p for p in Path(raw_dir).glob(f"{board}-*.json") if rx.match(p.name))
    return files[-1] if files else None


def load_board(path, board):
    """(jobs, None) if the board loaded; (None, reason) if it did not."""
    if path is None:
        return None, "no raw file"
    try:
        with open(path, encoding="utf-8") as f:
            attempts = json.load(f)["attempts"]
        last = attempts[-1]
    except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
        return None, f"unreadable raw file: {type(e).__name__}: {e}"
    if "error" in last:
        return None, last["error"]
    if last.get("status_code") != 200:
        return None, f"HTTP {last.get('status_code')}"
    body = last.get("body")
    if BOARDS[board] == "greenhouse" and isinstance(body, dict) and isinstance(body.get("jobs"), list):
        return body["jobs"], None
    if BOARDS[board] == "lever" and isinstance(body, list):
        return body, None
    return None, "unexpected response body"


def run(raw_dir):
    raw_dir = Path(raw_dir)
    boards, not_collected, results = {}, [], []
    for board, platform in BOARDS.items():
        path = latest_raw(raw_dir, board)
        jobs, err = load_board(path, board)
        raw_file = path.name if path else None
        if err is not None:
            not_collected.append(f"{board} not collected")
            boards[board] = {"collected": False, "raw_file": raw_file, "error": err}
            continue
        rs = [evaluate(normalize(j, platform, board)) for j in jobs]
        results += rs
        boards[board] = {"collected": True, "raw_file": raw_file, "postings": len(rs),
                         **{v: sum(r["verdict"] == v for r in rs) for v in ("relevant", "rejected", "cannot_tell")}}
    totals = {"postings": len(results),
              **{v: sum(r["verdict"] == v for r in results) for v in ("relevant", "rejected", "cannot_tell")}}
    return {"boards": boards, "not_collected": not_collected, "totals": totals,
            "ranked_kept": [r["id"] for r in rank_kept(results)],
            "cannot_tell": [r["id"] for r in results if r["verdict"] == "cannot_tell"],
            "postings": results}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run FILTER.md v1.1 over the newest raw file per board.")
    ap.add_argument("--raw-dir", default=str(HERE / "jobs" / "raw"))
    ap.add_argument("--out", default=str(HERE / "results.json"))
    args = ap.parse_args(argv)

    report = run(args.raw_dir)
    filter_md = (HERE / "FILTER.md").read_bytes()
    out = {"run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "filter_version": FILTER_VERSION,
           "filter_md_sha256": hashlib.sha256(filter_md).hexdigest(),
           "raw_dir": str(Path(args.raw_dir).resolve().relative_to(HERE)) if Path(args.raw_dir).resolve().is_relative_to(HERE) else args.raw_dir,
           **report}
    Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    for b, s in report["boards"].items():
        if s["collected"]:
            print(f"{b:<18} postings {s['postings']:>4}  relevant {s['relevant']:>3}  "
                  f"rejected {s['rejected']:>4}  cannot tell {s['cannot_tell']:>3}  ({s['raw_file']})")
    for msg in report["not_collected"]:
        print(msg)
    t = report["totals"]
    print(f"{'TOTAL':<18} postings {t['postings']:>4}  relevant {t['relevant']:>3}  "
          f"rejected {t['rejected']:>4}  cannot tell {t['cannot_tell']:>3}  -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
