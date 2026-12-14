"""Remove other people's data from postings BEFORE saving (REGISTER.md "Never" and "People").
Tests: ../tests/test_redact.py.

Removed: email addresses, phone numbers, LinkedIn recruiter tags (#LI- + two capitals + digits,
which are recruiter initials), and a name that follows a cue ("Recruiter:", "Contact:",
"hiring manager is", "reach out to"). Kept: work-mode tags like #LI-Hyb / #LI-Remote, salaries,
dates, year ranges.

Known limit: a name with no cue word in front of it (for example a signature line) is NOT caught.
"""

import re
from collections import Counter

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PHONE_US = re.compile(r"(?<![\w$.,+])(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\w)")
PHONE_INTL = re.compile(r"(?<![\w$])\+\d{1,3}(?:[\s.-]?\(?\d{1,4}\)?){2,5}(?!\d)")
RECRUITER_TAG = re.compile(r"#LI-[A-Z]{2}\d+\b")
PART = r"[A-Z](?:[a-z]+|'[A-Z][a-z]+)"          # Jane, Doe, O'Neil
NAME = PART + r"(?:[ -]" + PART + r"){1,2}"      # two or three parts: Jane Doe, Ana Lopez-Garcia
NAME_CUE = re.compile(r"(\b(?:[Rr]ecruiter|[Cc]ontact|[Hh]iring [Mm]anager|[Tt]alent [Pp]artner)\s*(?::|\bis\b)\s*"
                      r"|\b[Rr]each out to\s+)(" + NAME + r")")
MIN_INTL_DIGITS = 8


def _intl(m, counts):
    if sum(ch.isdigit() for ch in m.group(0)) < MIN_INTL_DIGITS:
        return m.group(0)
    counts["phone"] += 1
    return "[phone removed]"


def redact_text(s):
    counts = Counter()

    def sub(rx, tag, kind, text):
        def f(m):
            counts[kind] += 1
            return tag
        return rx.sub(f, text)

    out = sub(EMAIL, "[email removed]", "email", s)
    out = sub(PHONE_US, "[phone removed]", "phone", out)
    out = PHONE_INTL.sub(lambda m: _intl(m, counts), out)
    out = sub(RECRUITER_TAG, "[recruiter tag removed]", "recruiter_tag", out)

    def name(m):
        counts["name"] += 1
        return m.group(1) + "[name removed]"
    out = NAME_CUE.sub(name, out)
    return out, counts


def redact(obj):
    """Copy of obj (dicts, lists, strings) with every string redacted; plus the total counts."""
    total = Counter()

    def walk(x):
        if isinstance(x, str):
            out, c = redact_text(x)
            total.update(c)
            return out
        if isinstance(x, dict):
            return {k: walk(v) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        return x
    return walk(obj), total
