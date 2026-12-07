"""Claims and the checks that test them (evidence matrix; review #11-#15, #18, #21)."""

from agent import checks, claims, js3, records

flt = js3.filter_module()


def _fres(posting):
    return flt.evaluate(posting)


def _posting(title="Software Engineer", location="Boston, MA", description="We use TypeScript and React."):
    return {"id": "1", "board": "hubspotjobs", "title": title, "url": "https://www.hubspot.com/careers/jobs/1",
            "location": location, "description": description}


# ------------------------------------------------------------------ pay (#13, counterexample D)
def test_pay_prefers_lever_salary_range():
    job = {"salaryRange": {"min": 97000, "max": 130000, "currency": "USD", "interval": "per-year-salary"}}
    c = claims.pay_claim("lever", job, "The pay range is $97,000 - $130,000 per year.")
    assert c["source"] == "lever salaryRange" and c["value"]["min"] == 97000 and c["value"]["max"] == 130000


def test_pay_from_text_near_salary_word():
    c = claims.pay_claim("greenhouse", {}, "Benefits are great.\nThe base salary range for this role is $120,000 - $150,000 per year.")
    assert c["source"] == "text" and (c["value"]["min"], c["value"]["max"]) == (120000, 150000)
    assert c["value"]["interval"] == "year" and "$120,000" in c["quote"]


def test_pay_cannot_tell_without_dollar_amount_or_pay_word():
    assert claims.pay_claim("greenhouse", {}, "Competitive salary and equity.")["value"] == "cannot tell"
    assert claims.pay_claim("greenhouse", {}, "We passed $5B in revenue last year.")["value"] == "cannot tell"


def test_pay_check_rejects_a_stipend_the_producer_accepted():
    text = "We pay a $1,500 annual learning stipend."
    c = claims.pay_claim("greenhouse", {}, text)
    assert c["value"] != "cannot tell"                         # the producer is fooled (counterexample D)
    r = checks.check_pay(c, "greenhouse", {}, text)
    assert r["result"] == "fail" and "salary" in r["reason"]


def test_pay_check_passes_a_real_range():
    text = "The base salary range for this role is $120,000 - $150,000 per year."
    r = checks.check_pay(claims.pay_claim("greenhouse", {}, text), "greenhouse", {}, text)
    assert r["result"] == "pass"


def test_pay_currency_is_read_from_the_sentence_and_non_usd_is_cannot_tell():
    """Found on the offline run of Nov 26 data: CAD ranges were labelled USD and passed."""
    for text, cur in [("Compensation: $139,300—$139,300 CAD", "CAD"), ("💰 Base salary: CA$ 50,600 annually", "CAD"),
                      ("The salary range is $120,000—$154,000 USD", "USD"), ("Base pay: $120,000 - $150,000 per year", "USD (assumed)")]:
        c = claims.pay_claim("greenhouse", {}, text)
        assert c["value"]["currency"] == cur, text
        r = checks.check_pay(c, "greenhouse", {}, text)
        assert r["result"] == ("cannot_tell" if cur == "CAD" else "pass"), (text, r)


def test_pay_check_compares_salary_range_with_text():
    job = {"salaryRange": {"min": 97000, "max": 130000, "currency": "USD", "interval": "per-year-salary"}}
    agree = "Pay: $97,000 to $130,000."
    differ = "Compensation: $80,000 - $90,000."
    assert checks.check_pay(claims.pay_claim("lever", job, agree), "lever", job, agree)["result"] == "pass"
    assert checks.check_pay(claims.pay_claim("lever", job, differ), "lever", job, differ)["result"] == "fail"
    assert checks.check_pay(claims.pay_claim("lever", job, "No numbers."), "lever", job, "No numbers.")["result"] == "cannot_tell"


# ------------------------------------------------------------------ sponsorship (#12 accepted in part)
def test_sponsorship_exclusion_quote_is_checked_against_source():
    text = "Great team. We are unable to sponsor visas for this role."
    p = _posting(description=text)
    c = claims.sponsorship_claim(_fres(p), text)
    assert c["value"] == "excludes sponsorship" and "unable to sponsor" in c["quote"]
    assert checks.check_sponsorship(c, text)["result"] == "pass"
    assert checks.check_sponsorship(c, "Some other text.")["result"] == "fail"     # quote not in the stored source


def test_sponsorship_phrase_the_filter_misses_goes_to_cannot_tell():
    text = "Candidates must be authorized to work in the US without the need for visa sponsorship. TypeScript."
    p = _posting(description=text)
    c = claims.sponsorship_claim(_fres(p), text)
    assert c["value"] == "no exclusion found"                # FILTER.md check 5 passes it
    r = checks.check_sponsorship(c, text)
    assert r["result"] == "cannot_tell" and "visa sponsorship" in r["evidence"]


def test_sponsorship_silence_passes():
    text = "We use TypeScript."
    c = claims.sponsorship_claim(_fres(_posting(description=text)), text)
    assert checks.check_sponsorship(c, text)["result"] == "pass"


# ------------------------------------------------------------------ location (a second structured field)
def test_location_lever_country_disagrees():
    p = _posting(location="Austin, Texas, United States")
    c = claims.location_claim(_fres(p), p["location"])
    assert c["value"] == "US"
    assert checks.check_location(c, "lever", {"country": "AU"})["result"] == "fail"
    assert checks.check_location(c, "lever", {"country": "US"})["result"] == "pass"
    assert checks.check_location(c, "lever", {})["result"] == "cannot_tell"


def test_location_greenhouse_offices():
    p = _posting(location="Singapore")
    c = claims.location_claim(_fres(p), p["location"])
    assert c["value"] == "not US"
    assert checks.check_location(c, "greenhouse", {"offices": [{"location": "Singapore"}]})["result"] == "pass"
    assert checks.check_location(c, "greenhouse", {"offices": [{"location": "Cambridge, MA, USA"}]})["result"] == "fail"


def test_location_remote_claim_is_cannot_tell():
    p = _posting(location="Remote")
    c = claims.location_claim(_fres(p), p["location"])
    assert c["value"] == "cannot tell"


# ------------------------------------------------------------------ new (#11): memory lookup vs the board's own date
def test_new_claim_and_check():
    mem = {"postings": {"greenhouse:hubspotjobs:1": {}}, "boards": {"hubspotjobs": {"last_collected_at": "2026-11-27T12:00:00Z"}}}
    assert claims.new_claim("greenhouse:hubspotjobs:1", mem)["value"] is False
    c = claims.new_claim("greenhouse:hubspotjobs:2", mem)
    assert c["value"] is True
    old = {"first_published": "2026-11-20T10:00:00-05:00"}
    fresh = {"first_published": "2026-11-28T09:00:00-05:00"}
    prev = mem["boards"]["hubspotjobs"]["last_collected_at"]
    assert checks.check_new(c, "greenhouse", old, prev)["result"] == "fail"       # memory missed it
    assert checks.check_new(c, "greenhouse", fresh, prev)["result"] == "pass"
    assert checks.check_new(c, "greenhouse", fresh, None)["result"] == "cannot_tell"
    lever_old = {"createdAt": 1700000000000}                                       # 2023
    assert checks.check_new(c, "lever", lever_old, prev)["result"] == "fail"


# ------------------------------------------------------------------ summary numbers (planted error: 99 vs 42)
def _rows(n):
    return [{"key": f"greenhouse:hubspotjobs:{i}", "board": "hubspotjobs", "verdict": "rejected", "new": True} for i in range(n)]


def test_planted_99_in_claim_42_in_trace_is_caught():
    rows = _rows(42)
    summary = checks.recount(rows)
    summary["postings"] = 99                                   # PLANTED
    found = checks.check_summary(summary, rows)
    bad = [f for f in found if f["result"] == "fail"]
    assert bad == [{"field": "postings", "claimed": 99, "recount": 42, "result": "fail"}]


def test_true_summary_has_no_mismatch():
    rows = _rows(42)
    assert all(f["result"] == "pass" for f in checks.check_summary(checks.recount(rows), rows))


def test_recount_counts_each_field():
    rows = _rows(3) + [{"key": "lever:analyticpartners:a", "board": "analyticpartners", "verdict": "relevant", "new": False}]
    c = checks.recount(rows)
    assert c["postings"] == 4 and c["relevant"] == 1 and c["rejected"] == 3 and c["new"] == 3
    assert c["by_board"] == {"hubspotjobs": 3, "analyticpartners": 1}


# ------------------------------------------------------------------ provenance on every remembered fact (#21)
def test_every_fact_has_board_url_and_fetch_time():
    p = _posting()
    rec = records.build(platform="greenhouse", board="hubspotjobs", posting=p, fres=_fres(p),
                        list_url="https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs?content=true",
                        fetched_at="2026-11-27T12:00:00Z", run_id="R1", prev=None)
    records.set_status(rec, {"result": "live", "reason": "HTTP 200", "http_status": 200},
                       api_url=liveness_url(), checked_at="2026-11-27T12:01:00Z", run_id="R1")
    assert records.missing_provenance(rec) == []
    for name, fact in rec["facts"].items():
        assert fact["board"] == "hubspotjobs" and fact["url"].startswith("https://") and fact["fetched_at"]
    rec["facts"]["title"].pop("url")
    assert records.missing_provenance(rec) == ["title: url"]


def liveness_url():
    from agent import liveness
    return liveness.api_url("greenhouse", "hubspotjobs", "1")
