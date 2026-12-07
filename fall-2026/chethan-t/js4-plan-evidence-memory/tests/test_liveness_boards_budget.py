"""Liveness through the board API (X1, #10), board handoffs (#16, #17, counterexample B), budgets."""

import pytest

from agent import boards, budget, liveness

# ------------------------------------------------------------------ per-posting API URLs (X1)
def test_api_urls_are_on_allowed_hosts():
    from agent import policy
    gh = liveness.api_url("greenhouse", "hubspotjobs", "7351234")
    lv = liveness.api_url("lever", "analyticpartners", "0a1b-2c")
    assert gh == "https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs/7351234"
    assert lv == "https://api.lever.co/v0/postings/analyticpartners/0a1b-2c"
    policy.check_host(gh)
    policy.check_host(lv)


def test_posting_urls_are_blocked_which_is_why_X1_exists():
    from agent import policy
    for url in ("https://www.hubspot.com/careers/jobs/1", "https://jobs.lever.co/analyticpartners/x"):
        with pytest.raises(PermissionError):
            policy.check_host(url)


# ------------------------------------------------------------------ classify one per-posting response
@pytest.mark.parametrize("status", [404, 410])
def test_404_and_410_are_gone(status):
    r = liveness.classify("greenhouse", "1", status=status, body={"status": status})
    assert r["result"] == "gone" and str(status) in r["reason"]


def test_200_with_matching_id_and_title_is_live_greenhouse():
    r = liveness.classify("greenhouse", "1", status=200, body={"id": 1, "title": "Software Engineer", "content": "x"})
    assert r["result"] == "live"


def test_200_with_matching_id_and_text_is_live_lever():
    r = liveness.classify("lever", "ab-1", status=200, body={"id": "ab-1", "text": "Analyst", "descriptionPlain": "x"})
    assert r["result"] == "live"


def test_200_with_other_id_is_cannot_tell():
    assert liveness.classify("greenhouse", "1", status=200, body={"id": 2, "title": "t"})["result"] == "cannot_tell"


def test_200_without_title_is_cannot_tell():
    assert liveness.classify("greenhouse", "1", status=200, body={"id": 1})["result"] == "cannot_tell"


def test_200_whose_text_says_closed_is_cannot_tell():
    body = {"id": 1, "title": "SWE", "content": "<p>This job is no longer accepting applications.</p>"}
    r = liveness.classify("greenhouse", "1", status=200, body=body)
    assert r["result"] == "cannot_tell" and "closed" in r["reason"]


@pytest.mark.parametrize("status", [301, 302, 429, 500, 503])
def test_redirects_and_server_errors_are_cannot_tell(status):
    assert liveness.classify("lever", "x", status=status, body=None)["result"] == "cannot_tell"


def test_transport_error_is_cannot_tell():
    r = liveness.classify("lever", "x", error="TimeoutError: timed out")
    assert r["result"] == "cannot_tell" and "TimeoutError" in r["reason"]


# ------------------------------------------------------------------ board status and edge 2 -> 3
def _gh(*ids):
    return {"jobs": [{"id": int(i), "title": f"t{i}", "absolute_url": f"https://www.hubspot.com/careers/jobs/{i}"} for i in ids],
            "meta": {"total": len(ids)}}


def test_empty_board_is_not_confirmed_never_collected_as_empty():
    st = boards.board_status("greenhouse", {"status_code": 200, "body": {"jobs": [], "meta": {"total": 0}}})
    assert st["status"] == "not_confirmed" and st["count"] == 0


def test_non_200_and_errors_are_not_collected():
    assert boards.board_status("lever", {"status_code": 503, "body": None})["status"] == "not_collected"
    assert boards.board_status("lever", {"error": "TimeoutError: x"})["status"] == "not_collected"
    assert boards.board_status("greenhouse", {"status_code": 200, "body": {"oops": 1}})["status"] == "not_collected"


def test_count_below_reported_total_is_partial():
    body = _gh("1", "2")
    body["meta"]["total"] = 5
    assert boards.board_status("greenhouse", {"status_code": 200, "body": body})["status"] == "partial"


def test_full_board_is_collected():
    st = boards.board_status("greenhouse", {"status_code": 200, "body": _gh("1", "2")})
    assert st["status"] == "collected" and st["count"] == 2 and st["total"] == 2


def test_lever_has_no_total():
    st = boards.board_status("lever", {"status_code": 200, "body": [{"id": "a", "text": "t", "hostedUrl": "u"}]})
    assert st["status"] == "collected" and st["total"] is None


def test_edge_2_3_flags_missing_fields_and_duplicate_ids():
    jobs = [{"id": 1, "title": "a", "absolute_url": "u1"}, {"id": 1, "title": "b", "absolute_url": "u2"},
            {"id": 2, "title": "", "absolute_url": "u3"}]
    problems = boards.posting_problems("greenhouse", jobs)
    assert any("duplicate id 1" in p for p in problems)
    assert any("2" in p and "title" in p for p in problems)
    assert boards.posting_problems("greenhouse", _gh("1", "2")["jobs"]) == []


# ------------------------------------------------------------------ budgets (PLAN.md section 5)
def test_network_budget_refuses_before_the_request():
    b = budget.Budget(network=2, claude=1, seconds=600)
    b.spend("network")
    b.spend("network")
    with pytest.raises(budget.BudgetExceeded):
        b.spend("network")
    assert b.used["network"] == 2


def test_time_budget():
    clock = iter([0.0, 700.0])
    b = budget.Budget(network=1, claude=1, seconds=600, clock=lambda: next(clock))
    assert b.out_of_time() is True
