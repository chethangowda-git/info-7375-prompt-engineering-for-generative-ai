"""REGISTER.md "Never: store another person's data". Written before gate/redact.py exists.

Every name, email and phone number below is SYNTHETIC (example.com / 555 numbers / made-up names).
"""

import pytest

from gate import redact as R


@pytest.mark.parametrize("text,gone,kind", [
    ("Questions? Email jane.doe@example.com today.", "jane.doe@example.com", "email"),
    ("&lt;a href=&quot;mailto:talent@example.co.uk&quot;&gt;", "talent@example.co.uk", "email"),
    ("Call (617) 555-0142 for details.", "555-0142", "phone"),
    ("Call 617-555-0142.", "617-555-0142", "phone"),
    ("Call +1 617.555.0142.", "617.555.0142", "phone"),
    ("Dublin office: +353 1 555 0142.", "+353 1 555 0142", "phone"),
    ("Recruiter: Jane Doe", "Jane Doe", "name"),
    ("Your hiring manager is Priya Raman.", "Priya Raman", "name"),
    ("Please reach out to Tom O'Neil with questions.", "Tom O'Neil", "name"),
    ("Contact: Ana Lopez-Garcia", "Ana Lopez-Garcia", "name"),
    ("#LI-CD3 #LI-Remote", "#LI-CD3", "recruiter_tag"),
])
def test_removes_personal_data(text, gone, kind):
    out, counts = R.redact_text(text)
    assert gone not in out
    assert counts[kind] >= 1


@pytest.mark.parametrize("text", [
    "The base salary range is $120,000 - $150,000 per year.",
    "Start date 2026-12-12; requisition 2026-01234.",
    "3-5 years of experience with TypeScript.",
    "#LI-Hyb",                       # Analytic Partners' hybrid-work tag: not a person
    "#LI-Remote",
    "Contact Center Agent",          # a job title, not a name after a cue
    "Work with our Recruiter Team.",
    "We grew 25% to +120 customers.",
])
def test_leaves_job_text_alone(text):
    out, counts = R.redact_text(text)
    assert out == text and sum(counts.values()) == 0


def test_recursive_on_board_json_and_counts():
    body = {"jobs": [{"id": 1, "title": "Software Engineer", "content": "Email a@example.com or call 617-555-0142",
                      "metadata": [{"name": "Recruiter", "value": "Recruiter: Jane Doe"}]}],
            "meta": {"total": 1}}
    out, counts = R.redact(body)
    s = str(out)
    assert "a@example.com" not in s and "617-555-0142" not in s and "Jane Doe" not in s
    assert out["jobs"][0]["id"] == 1 and out["meta"]["total"] == 1 and out["jobs"][0]["title"] == "Software Engineer"
    assert dict(counts) == {"email": 1, "phone": 1, "name": 1}
    assert body["jobs"][0]["content"].startswith("Email a@example.com")      # input not mutated


def test_placeholders_say_what_was_removed():
    out, _ = R.redact_text("Recruiter: Jane Doe, jane@example.com, 617-555-0142 #LI-AB1")
    for tag in ("[name removed]", "[email removed]", "[phone removed]", "[recruiter tag removed]"):
        assert tag in out
