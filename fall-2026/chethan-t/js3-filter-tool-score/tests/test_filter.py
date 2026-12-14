"""Tests for filter.py against FILTER.md v1.1.

Pattern for the wrong versions: each guarantee is a `*_holds()` function. The
real filter must make it True; the matching wrong version from wrong_versions.py,
patched in, must make it False. Both directions are asserted, so every one of
these tests fails on the wrong version and passes on the real one.
"""

import json

import pytest

import filter as flt
import wrong_versions as wrong


# ------------------------------------------------------------------ helpers
def posting(title="Software Engineer", location="Boston, MA",
            description="You will build web apps in React.", pid="p1", board="hubspotjobs"):
    return {"id": pid, "board": board, "title": title, "url": f"https://example.test/{pid}",
            "location": location, "description": description}


def check(result, n):
    return next(c for c in result["checks"] if c["check"] == n)


def gh_job(jid, title="Software Engineer", location="Boston, MA",
           content="&lt;p&gt;We use React.&lt;/p&gt;"):
    job = {"id": jid, "title": title, "absolute_url": f"https://job-boards.greenhouse.io/x/jobs/{jid}"}
    if location is not None:
        job["location"] = {"name": location}
    if content is not None:
        job["content"] = content
    return job


def lever_job(jid, text="Software Engineer", location="New York, New York, United States",
              description="We build data products.", lists=None, additional=""):
    cats = {} if location is None else {"location": location}
    return {"id": jid, "text": text, "hostedUrl": f"https://jobs.lever.co/x/{jid}",
            "categories": cats, "descriptionPlain": description,
            "lists": lists if lists is not None else [], "additionalPlain": additional}


def write_raw(folder, board, *, status=200, body=None, error=None, stamp="20261126T000000Z"):
    attempt = {"fetched_at": "2026-11-26T00:00:00+00:00"}
    if error:
        attempt["error"] = error
    else:
        attempt.update({"status_code": status, "body": body})
    path = folder / f"{board}-{stamp}.json"
    path.write_text(json.dumps({"board": board, "url": "https://x", "run_at": "2026-11-26T00:00:00+00:00",
                                "attempts": [attempt]}), encoding="utf-8")
    return path


# ================================================================== W1
def w1_holds():
    inside = flt.evaluate(posting(description="We build tools."))          # "ui" inside "build"
    whole = flt.evaluate(posting(description="You will own the UI."))
    return (check(inside, 6)["result"] == "fail" and check(inside, 6)["matched"] == []
            and check(whole, 6)["matched"] == ["UI"])


def test_w1_real_filter_matches_whole_words_only():
    assert w1_holds()


def test_w1_substring_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "count_words", wrong.count_words_substring)
    assert not w1_holds()


# ================================================================== W2
SILENT = "You will build web apps in Angular and TypeScript. Great benefits."


def w2_holds():
    silent = flt.label_claim("sponsors visas", SILENT)
    negative = flt.label_claim("sponsors visas", "Great team. We are unable to sponsor visas for this role.")
    silent_passes_check5 = check(flt.evaluate(posting(description=SILENT)), 5)["result"] == "pass"
    return (silent_passes_check5
            and silent["label"] == "insufficient" and silent["quote"] is None
            and silent["say"] == "I cannot tell"
            and negative["label"] == "contradicted"
            and negative["quote"] == "We are unable to sponsor visas for this role.")


def test_w2_real_filter_says_i_cannot_tell_on_silence():
    assert w2_holds()


def test_w2_silence_as_support_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "label_claim", wrong.label_claim_silence_is_support)
    assert not w2_holds()


def test_w2_supported_needs_a_quoted_sentence():
    r = flt.label_claim("sponsors visas", "Hybrid role. Visa sponsorship is available for this role.")
    assert r["label"] == "supported"
    assert r["quote"] == "Visa sponsorship is available for this role."
    assert r["say"] is None


def not_able_holds():
    r = flt.label_claim("sponsors visas", "Great role. We are not able to sponsor visas at this time.")
    return (r["label"] == "contradicted"
            and r["quote"] == "We are not able to sponsor visas at this time."
            and "able to sponsor" not in flt.CLAIMS["sponsors visas"]["support"])


def test_not_able_to_sponsor_is_contradicted_never_supported():
    assert not_able_holds()


def test_support_first_with_able_to_sponsor_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "label_claim", wrong.label_claim_support_first)
    assert not not_able_holds()


def test_w2_keyword_alone_is_not_support():
    # "sponsor" appears, but not as a statement that the employer sponsors visas
    r = flt.label_claim("sponsors visas", "We proudly sponsor local hackathons.")
    assert r["label"] == "insufficient"
    assert r["say"] == "I cannot tell"


# ================================================================== W3
def w3_holds():
    repetitive = flt.evaluate(posting(pid="repetitive", description=" ".join(["We use React."] * 20)))
    broad = flt.evaluate(posting(pid="broad", description="Angular, TypeScript and REST APIs."))
    ranked = flt.rank_kept([repetitive, broad])  # repetitive first in the input on purpose
    return [r["id"] for r in ranked] == ["broad", "repetitive"]


def test_w3_real_ranking_counts_each_topic_word_once():
    assert w3_holds()


def test_w3_count_repeats_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "topic_score", wrong.topic_score_counts_repeats)
    assert not w3_holds()


def test_w3_rank_includes_only_relevant_postings():
    kept = flt.evaluate(posting(pid="kept"))
    rejected = flt.evaluate(posting(pid="rej", title="Account Executive"))
    assert [r["id"] for r in flt.rank_kept([rejected, kept])] == ["kept"]


# ================================================================== missing fields
def missing_holds(tmp_path):
    no_desc = flt.evaluate(posting(description=None))
    no_loc = flt.evaluate(posting(location=None))
    write_raw(tmp_path, "hubspotjobs", body={"jobs": [gh_job(1, content=None), gh_job(2)]})
    write_raw(tmp_path, "analyticpartners", body=[lever_job("L1", location=None)])
    write_raw(tmp_path, "atlassp", body={"jobs": []})
    report = flt.run(tmp_path)
    return (no_desc["verdict"] == "cannot_tell" and "missing description" in no_desc["cannot_tell"]
            and no_loc["verdict"] == "cannot_tell" and "missing location" in no_loc["cannot_tell"]
            and sorted(report["cannot_tell"]) == ["1", "L1"]
            and report["boards"]["hubspotjobs"]["cannot_tell"] == 1)


def test_missing_fields_go_to_cannot_tell(tmp_path):
    assert missing_holds(tmp_path)


def test_missing_fields_ignored_version_is_caught(tmp_path, monkeypatch):
    monkeypatch.setattr(flt, "missing_fields", wrong.missing_fields_ignored)
    assert not missing_holds(tmp_path)


def test_remote_with_no_country_is_cannot_tell():
    r = flt.evaluate(posting(location="Remote"))
    assert r["verdict"] == "cannot_tell"
    assert check(r, 4)["result"] == "cannot_tell"


# ================================================================== board failure
def board_failure_holds(tmp_path):
    write_raw(tmp_path, "atlassp", status=404, body={"status": 404, "error": "Job not found"})
    write_raw(tmp_path, "hubspotjobs", body={"jobs": [gh_job(1)]})
    # analyticpartners: no raw file at all
    report = flt.run(tmp_path)
    return (report["not_collected"] == ["atlassp not collected", "analyticpartners not collected"]
            and report["boards"]["atlassp"]["collected"] is False
            and report["boards"]["hubspotjobs"]["collected"] is True
            and report["boards"]["hubspotjobs"]["postings"] == 1
            and report["boards"]["hubspotjobs"]["relevant"] == 1)


def test_board_failure_reported_and_run_continues(tmp_path):
    assert board_failure_holds(tmp_path)


def test_failure_as_empty_board_version_is_caught(tmp_path, monkeypatch):
    monkeypatch.setattr(flt, "load_board", wrong.load_board_failure_as_empty)
    assert not board_failure_holds(tmp_path)


def test_transport_error_is_not_collected(tmp_path):
    write_raw(tmp_path, "atlassp", error="TimeoutError: timed out after 30s")
    write_raw(tmp_path, "hubspotjobs", body={"jobs": []})
    write_raw(tmp_path, "analyticpartners", body=[])
    assert flt.run(tmp_path)["not_collected"] == ["atlassp not collected"]


def test_empty_board_is_collected_not_failed(tmp_path):
    write_raw(tmp_path, "atlassp", body={"jobs": []})
    write_raw(tmp_path, "hubspotjobs", body={"jobs": []})
    write_raw(tmp_path, "analyticpartners", body=[])
    report = flt.run(tmp_path)
    assert report["not_collected"] == []
    assert report["boards"]["atlassp"] == {**report["boards"]["atlassp"], "collected": True, "postings": 0}


def test_latest_raw_file_is_used_and_lookalike_board_names_ignored(tmp_path):
    write_raw(tmp_path, "hubspotjobs", body={"jobs": [gh_job(1)]}, stamp="20261110T000000Z")
    write_raw(tmp_path, "hubspotjobs", body={"jobs": [gh_job(1), gh_job(2)]}, stamp="20261126T000000Z")
    write_raw(tmp_path, "atlassp-doesnotexist", status=404, body=None)  # must not be read as atlassp
    write_raw(tmp_path, "analyticpartners", body=[])
    report = flt.run(tmp_path)
    assert report["boards"]["hubspotjobs"]["postings"] == 2
    assert report["not_collected"] == ["atlassp not collected"]  # atlassp has no file of its own


# ================================================================== v1.4 REST
def topic_matched(desc):
    return check(flt.evaluate(posting(description=desc)), 6)["matched"]


@pytest.mark.parametrize("desc,matched", [
    ("You will design REST APIs for our platform.", ["REST APIs"]),    # plural matches
    ("We build a REST API in Go.", ["REST API"]),                      # singular matches
    ("Build RESTful services.", ["RESTful"]),                          # RESTful matches
    ('An additional "week of rest" in August.', []),                   # the word "rest" does not
    ("Enjoy a restful weekend retreat.", []),                          # the adjective does not
])
def test_check6_rest_v14(desc, matched):
    assert topic_matched(desc) == matched


def rest_holds():
    return (topic_matched("You will design REST APIs for our platform.") == ["REST APIs"]
            and topic_matched('An additional "week of rest" in August.') == []
            and topic_matched("Enjoy a restful weekend retreat.") == []
            and topic_matched("Build RESTful services.") == ["RESTful"])


def test_rest_v14_holds():
    assert rest_holds()


def test_v13_bare_rest_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "TOPIC_WORDS", wrong.TOPIC_WORDS_V13)
    assert not rest_holds()


def test_case_insensitive_restful_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "CASE_SENSITIVE_WORDS", frozenset())
    assert not rest_holds()


# ================================================================== HTML stripping
def html_holds():
    gh = flt.normalize(gh_job(1, content="&lt;div class=&quot;ui-panel&quot;&gt;Sales &amp;amp; growth&lt;/div&gt;"),
                       "greenhouse", "hubspotjobs")
    r = flt.evaluate(gh)
    return gh["description"] == "Sales & growth" and check(r, 6)["matched"] == []


def test_html_is_stripped_before_matching():
    assert html_holds()


def test_unstripped_html_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "strip_html", wrong.strip_html_noop)
    assert not html_holds()


# ================================================================== Lever mapping
def test_lever_mapping_uses_text_location_descriptionplain_lists_and_additional():
    job = lever_job("L1", text="Frontend Engineer", location="Miami, Florida, United States",
                    description="Join our analytics team.",
                    lists=[{"text": "What you'll do", "content": "<li>Build the <b>Angular</b> app</li>"}],
                    additional="We also like Python.")  # additionalPlain IS in the mapping since v1.2
    p = flt.normalize(job, "lever", "analyticpartners")
    assert (p["id"], p["title"], p["location"], p["url"]) == (
        "L1", "Frontend Engineer", "Miami, Florida, United States", "https://jobs.lever.co/x/L1")
    assert "Angular" in p["description"] and "Python" in p["description"]
    assert check(flt.evaluate(p), 6)["matched"] == ["Angular", "Python"]


def additional_holds():
    job = lever_job("L2", text="Software Engineer", description="Build React apps.",
                    additional="Please note: we will not sponsor visas for this position.")
    return check(flt.evaluate(flt.normalize(job, "lever", "analyticpartners")), 5)["matched"] == ["will not sponsor"]


def test_check5_phrase_in_lever_additionalplain_is_caught():
    assert additional_holds()


def test_lever_mapping_without_additional_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "normalize", wrong.normalize_lever_without_additional)
    assert not additional_holds()


def test_greenhouse_mapping():
    p = flt.normalize(gh_job(42, title="SDE II", location="Cambridge, MA, USA"), "greenhouse", "hubspotjobs")
    assert (p["id"], p["title"], p["location"]) == ("42", "SDE II", "Cambridge, MA, USA")
    assert p["description"] == "We use React."


# ================================================================== the six checks
@pytest.mark.parametrize("title,ok", [
    ("Software Engineer II", True),
    ("senior software developer", True),
    ("Full Stack Engineer", True),
    ("Frontend Developer", True),
    ("SDE", True),
    ("SWE Intern", True),
    ("Software Engineering Manager", False),   # "Software Engineering" is not "software engineer"
    ("Front-End Engineer", False),             # whole-word "frontend" only, per FILTER.md
    ("Solutions Engineer", False),
])
def test_check1_role(title, ok):
    assert (check(flt.evaluate(posting(title=title)), 1)["result"] == "pass") is ok


@pytest.mark.parametrize("title,ok", [
    ("Software Engineer", True),
    ("Staff Software Engineer", False),
    ("Principal Software Engineer", False),
    ("Software Engineer, Director's Office", False),
])
def test_check2_seniority(title, ok):
    assert (check(flt.evaluate(posting(title=title)), 2)["result"] == "pass") is ok


@pytest.mark.parametrize("title,desc,ok", [
    ("Software Engineer", "React. No years stated.", True),            # not Senior/Lead: check 3 n/a
    ("Senior Software Engineer", "2+ years of experience with React.", True),
    ("Senior Software Engineer", "3-5 years of professional experience in React.", True),
    ("Senior Software Engineer", "5+ years of experience building React apps.", False),
    ("Senior Software Engineer", "Deep React experience.", False),     # none stated -> fail
    ("Lead Software Engineer", "At least two years of experience. 6+ years of experience preferred. React.", True),
])
def test_check3_experience(title, desc, ok):
    assert (check(flt.evaluate(posting(title=title, description=desc)), 3)["result"] == "pass") is ok


@pytest.mark.parametrize("loc,result", [
    ("Cambridge, MA, USA", "pass"),
    ("Remote - USA", "pass"),
    ("Miami, Florida, United States", "pass"),
    ("Boston, MA", "pass"),
    ("Washington, D.C., U.S.", "pass"),
    ("Remote - Germany", "fail"),
    ("Flex - Toronto, Canada", "fail"),
    ("Sydney, New South Wales", "fail"),
    ("Remote", "cannot_tell"),
    ("Remote, ", "cannot_tell"),
])
def test_check4_location(loc, result):
    assert check(flt.evaluate(posting(location=loc)), 4)["result"] == result


@pytest.mark.parametrize("phrase", [
    "unable to sponsor", "will not sponsor", "not able to sponsor", "no sponsorship",
    "without sponsorship", "U.S. citizen", "US citizenship", "security clearance",
    "not eligible for visa sponsorship", "not eligible for sponsorship",
])
def test_check5_each_phrase_fails(phrase):
    r = flt.evaluate(posting(description=f"React role. Note: {phrase} applies here."))
    assert check(r, 5)["result"] == "fail"
    assert check(r, 5)["matched"] == [phrase]


# The sentence found in Analytic Partners posting 006928a3 (FILTER.md v1.3).
NOT_ELIGIBLE = "Data science co-op in Miami. This position is not eligible for visa sponsorship."


def not_eligible_holds():
    r = flt.evaluate(posting(description=NOT_ELIGIBLE))
    claim = flt.label_claim("sponsors visas", NOT_ELIGIBLE)
    return (check(r, 5)["result"] == "fail"
            and check(r, 5)["matched"] == ["not eligible for visa sponsorship"]
            and claim["label"] == "contradicted"
            and claim["quote"] == "This position is not eligible for visa sponsorship.")


def test_not_eligible_for_visa_sponsorship_fails_check5():
    assert not_eligible_holds()


def test_v12_phrase_list_version_is_caught(monkeypatch):
    monkeypatch.setattr(flt, "AUTH_PHRASES", wrong.AUTH_PHRASES_V12)
    assert not not_eligible_holds()


def test_check5_silent_passes():
    assert check(flt.evaluate(posting(description=SILENT)), 5)["result"] == "pass"


def test_all_checks_run_and_every_failure_is_recorded():
    r = flt.evaluate(posting(title="Principal Account Executive", location="Berlin, Germany",
                             description="Sales targets."))
    assert r["verdict"] == "rejected"
    assert r["failed_checks"] == [1, 2, 4, 6]
    assert check(r, 2)["matched"] == ["Principal"]


def test_exactly_one_failed_check_is_recorded_as_one():
    r = flt.evaluate(posting(title="Principal Software Engineer"))
    assert r["failed_checks"] == [2]


def test_relevant_when_all_six_pass():
    r = flt.evaluate(posting())
    assert r["verdict"] == "relevant" and r["failed_checks"] == [] and r["cannot_tell"] == []
