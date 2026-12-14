"""APPROVAL.md v1, clause by clause. Written before gate/core.py exists.

All postings here are SYNTHETIC (made up for the test); no network.
"""

import copy
from datetime import datetime, timedelta, timezone

import pytest

from gate import core as G

BOARDS = ["analyticpartners", "atlassp", "hubspotjobs"]
SCOPE = {"boards": BOARDS, "run_date": "2026-12-12"}
T0 = datetime(2026, 12, 12, 15, 0, 0, tzinfo=timezone.utc)


def cand(i, *, verdict="relevant", score=0.5, topic=1, location="pass", auth="pass", text="Build UI in Angular.",
         failed=None, extra=""):
    return {"board": "hubspotjobs", "platform": "greenhouse", "id": f"SYNTHETIC-{i}",
            "title": f"Software Engineer {i}", "url": f"https://example.invalid/jobs/{i}", "verdict": verdict,
            "failed_checks": failed if failed is not None else ([] if verdict != "rejected" else [1]),
            "cannot_tell_reasons": [], "score": score, "topic_score": topic,
            "checks": {"location": location, "work_authorization": auth}, "text": text, "extra": extra}


def proposal(cands, label="SYNTHETIC", run_id="20261212T150000Z"):
    return G.build_proposal(proposal_id=f"{label}-test", run_id=run_id, label=label, scope=SCOPE,
                            candidates=cands, built_at="2026-12-12T15:00:00Z")


def approve(p, *, at=T0, approver="Chethan", fp=None, simulated=False, decision="approve"):
    return G.make_approval(p, approver=approver, fingerprint=fp or p["fingerprint"], now=at,
                           simulated=simulated, simulated_by="pytest" if simulated else None, decision=decision)


def live(p):
    return {"result": "live", "reason": "HTTP 200 (SYNTHETIC)", "http_status": 200,
            "title": p["title"], "url": p["url"], "verdict": p["verdict"]}


# ------------------------------------------------------------------ section 3: fingerprint
def test_fingerprint_is_sha256_hex_and_deterministic():
    p1, p2 = proposal([cand(1), cand(2)]), proposal([cand(1), cand(2)])
    assert len(p1["fingerprint"]) == 64 and int(p1["fingerprint"], 16) >= 0
    assert p1["fingerprint"] == p2["fingerprint"] == G.proposal_fingerprint(p1)


def test_fingerprint_fixed_order_and_ignores_score():
    a = proposal([cand(1, score=0.9), cand(2, score=0.1)])
    b = proposal([cand(2, score=0.9), cand(1, score=0.1)])          # same postings, other scores, other rank
    assert [x["id"] for x in a["shortlist"]] != [x["id"] for x in b["shortlist"]]
    assert a["fingerprint"] == b["fingerprint"]


@pytest.mark.parametrize("field,value", [("id", "SYNTHETIC-99"), ("title", "Changed title"),
                                         ("url", "https://example.invalid/other"), ("verdict", "cannot_tell")])
def test_changing_one_posting_field_changes_fingerprint(field, value):
    base = proposal([cand(1), cand(2)])
    p = copy.deepcopy(base)
    p["shortlist"][1][field] = value
    assert G.proposal_fingerprint(p) != base["fingerprint"]


def test_scope_is_in_the_fingerprint():
    base = proposal([cand(1)])
    for scope in ({"boards": BOARDS, "run_date": "2026-12-13"}, {"boards": BOARDS[:2], "run_date": "2026-12-12"}):
        p = copy.deepcopy(base)
        p["scope"] = scope
        assert G.proposal_fingerprint(p) != base["fingerprint"]


def test_empty_shortlist_is_a_proposal_with_a_fingerprint():
    p = proposal([cand(1, verdict="rejected")])
    assert p["shortlist"] == [] and len(p["fingerprint"]) == 64


# ------------------------------------------------------------------ section 6: attention budget
def test_queue_over_10_shows_top_10_by_score_and_defers_the_rest():
    p = proposal([cand(i, score=i / 100) for i in range(12)])
    assert len(p["shortlist"]) == G.ATTENTION == 10
    assert [x["id"] for x in p["shortlist"]][:2] == ["SYNTHETIC-11", "SYNTHETIC-10"]
    deferred = {d["id"]: d["reason"] for d in p["deferred"]}
    assert set(deferred) == {"SYNTHETIC-0", "SYNTHETIC-1"}
    assert all("attention budget" in r for r in deferred.values())


def test_deferred_postings_are_never_covered_by_the_approval():
    p = proposal([cand(i, score=i / 100) for i in range(12)])
    ids_in_fp = {x["id"] for x in p["shortlist"]}
    assert "SYNTHETIC-0" not in ids_in_fp
    out = G.decide(p, approve(p), now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "act" and {x["id"] for x in out["postings"]} == ids_in_fp


# ------------------------------------------------------------------ section 4: defer + escalate in the proposal
def test_must_know_cannot_tell_is_deferred_not_shortlisted():
    p = proposal([cand(1, location="cannot_tell"), cand(2, auth="cannot_tell"), cand(3)])
    assert [x["id"] for x in p["shortlist"]] == ["SYNTHETIC-3"]
    assert {d["id"] for d in p["deferred"]} == {"SYNTHETIC-1", "SYNTHETIC-2"}
    assert all("cannot tell" in d["reason"] for d in p["deferred"])


def test_filter_cannot_tell_with_no_failed_check_is_deferred():
    p = proposal([cand(1, verdict="cannot_tell", failed=[]), cand(2, verdict="cannot_tell", failed=[1])])
    assert [d["id"] for d in p["deferred"]] == ["SYNTHETIC-1"]           # 2 fails check 1 anyway: skipped


@pytest.mark.parametrize("text,why", [
    ("This is an unpaid internship.", "unpaid"),
    ("This is an independent contractor position.", "contractor"),
    ("The company does not participate in E-Verify.", "E-Verify"),
    ("Must be authorized to work in the US without sponsorship, now or in the future.", "now or in the future"),
])
def test_opt_questions_escalate_to_the_dso(text, why):
    p = proposal([cand(1, text=text)])
    assert p["shortlist"] == []
    [e] = p["escalate"]
    assert e["id"] == "SYNTHETIC-1" and "DSO" in e["to"] and any(why in w["reason"] for w in e["why"])


def test_register_deferral_case_escalates_even_though_the_filter_rejects_it():
    """FILTER check 5 rejects "without sponsorship"; REGISTER.md says the OPT question is the DSO's."""
    text = "Must be authorized to work in the US without sponsorship, now or in the future."
    p = proposal([cand(1, verdict="rejected", failed=[5], text=text)])
    assert [e["id"] for e in p["escalate"]] == ["SYNTHETIC-1"]


def test_rejected_on_other_checks_is_not_escalated():
    text = "Must be authorized to work in the US without sponsorship, now or in the future."
    p = proposal([cand(1, verdict="rejected", failed=[4, 5], text=text)])
    assert p["escalate"] == [] and p["shortlist"] == []


# ------------------------------------------------------------------ section 2: the predicate
def test_valid_approval_lets_the_gate_act():
    p = proposal([cand(1)])
    out = G.decide(p, approve(p), now=T0 + timedelta(hours=1), newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "act", out


def test_no_approval_means_not_approved_and_no_recheck():
    p = proposal([cand(1)])
    called = []
    out = G.decide(p, None, now=T0, newer_run=None, recheck=lambda x: called.append(x), paused=False)
    assert out["decision"] == "not_approved" and called == []


def test_fingerprint_mismatch_refuses():
    p = proposal([cand(1)])
    out = G.decide(p, approve(p, fp="0" * 64), now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse" and any("fingerprint" in r for r in out["reasons"])


def test_changed_posting_refuses_the_old_approval():
    """The demo in miniature: approve, change one posting, rebuild: the old yes no longer covers it."""
    old = proposal([cand(1), cand(2)])
    yes = approve(old)
    changed = cand(2)
    changed["title"] = "Software Engineer 2 (now a sales role)"
    new = proposal([cand(1), changed])
    assert new["fingerprint"] != old["fingerprint"]
    out = G.decide(new, yes, now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse" and any("fingerprint" in r for r in out["reasons"])


def test_proposal_file_edited_after_it_was_built_refuses():
    p = proposal([cand(1)])
    yes = approve(p)
    p["shortlist"][0]["url"] = "https://example.invalid/swapped"      # fingerprint field left as it was
    out = G.decide(p, yes, now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse"


def test_scope_mismatch_refuses():
    p = proposal([cand(1)])
    yes = approve(p)
    yes["scope"] = {"boards": BOARDS, "run_date": "2026-12-11"}
    out = G.decide(p, yes, now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse" and any("scope" in r for r in out["reasons"])


def test_expires_24_hours_after_approval():
    p = proposal([cand(1)])
    yes = approve(p, at=T0)
    ok = G.decide(p, yes, now=T0 + timedelta(hours=23, minutes=59), newer_run=None, recheck=live, paused=False)
    late = G.decide(p, yes, now=T0 + timedelta(hours=24), newer_run=None, recheck=live, paused=False)
    assert ok["decision"] == "act"
    assert late["decision"] == "refuse" and any("expired" in r for r in late["reasons"])


def test_expiry_is_computed_from_approved_at_not_a_stored_field():
    p = proposal([cand(1)])
    yes = approve(p, at=T0)
    yes["expires_at"] = "2099-01-01T00:00:00Z"
    out = G.decide(p, yes, now=T0 + timedelta(hours=25), newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse"


def test_next_run_expires_the_approval():
    p = proposal([cand(1)])
    out = G.decide(p, approve(p), now=T0, newer_run="20261212T180000Z", recheck=live, paused=False)
    assert out["decision"] == "refuse" and any("newer run" in r for r in out["reasons"])


@pytest.mark.parametrize("who", ["Claude", "Instructor", "", "Chethan2"])
def test_approver_must_be_chethan(who):
    p = proposal([cand(1)])
    out = G.decide(p, approve(p, approver=who), now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse" and any("not Chethan" in r for r in out["reasons"])


def test_simulated_approval_never_counts_on_a_real_proposal():
    p = proposal([cand(1)], label="REAL")
    out = G.decide(p, approve(p, simulated=True), now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse" and any("SIMULATED" in r for r in out["reasons"])


def test_simulated_approval_may_drive_a_synthetic_demo():
    p = proposal([cand(1)], label="SYNTHETIC")
    out = G.decide(p, approve(p, simulated=True), now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "act"


def test_chethans_refusal_record_refuses():
    p = proposal([cand(1)])
    out = G.decide(p, approve(p, decision="refuse"), now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse" and any("refused" in r for r in out["reasons"])


# ------------------------------------------------------------------ section 4: re-check before acting
def test_gone_posting_refuses_before_acting():
    p = proposal([cand(1), cand(2)])

    def recheck(x):
        if x["id"] == "SYNTHETIC-2":
            return {"result": "gone", "reason": "HTTP 404 for this posting id", "http_status": 404,
                    "title": None, "url": None, "verdict": None}
        return live(x)
    out = G.decide(p, approve(p), now=T0, newer_run=None, recheck=recheck, paused=False)
    assert out["decision"] == "refuse"
    bad = [x for x in out["postings"] if x["decision"] == "refuse"]
    assert [x["id"] for x in bad] == ["SYNTHETIC-2"] and "404" in bad[0]["reasons"][0]


def _with_rejected_posting():
    """A hand-made shortlist (like the SYNTHETIC recovery) holding one posting the filter rejected."""
    p = proposal([cand(1), cand(2)])
    p["shortlist"][1]["verdict"] = "rejected"
    p["fingerprint"] = G.proposal_fingerprint(p)
    return p


def test_filter_rejected_posting_refuses_even_if_live_and_unchanged():
    """Review finding 1: APPROVAL.md section 4, "a shortlisted posting fails a check" -> refuse."""
    p = _with_rejected_posting()
    out = G.decide(p, approve(p), now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "refuse"
    bad = [x for x in out["postings"] if x["decision"] == "refuse"]
    assert [x["id"] for x in bad] == ["SYNTHETIC-2"] and any("rejected" in r for r in bad[0]["reasons"])


def test_filter_rejected_posting_refuses_even_if_the_board_cannot_be_reached():
    p = _with_rejected_posting()

    def recheck(x):
        return {"result": "cannot_tell", "reason": "HTTP 429", "http_status": 429, "title": None, "url": None, "verdict": None}
    out = G.decide(p, approve(p), now=T0, newer_run=None, recheck=recheck, paused=False)
    assert out["decision"] == "refuse"


def test_posting_changed_on_the_board_refuses():
    p = proposal([cand(1)])

    def recheck(x):
        return {**live(x), "title": "Account Executive"}
    out = G.decide(p, approve(p), now=T0, newer_run=None, recheck=recheck, paused=False)
    assert out["decision"] == "refuse" and "changed" in out["postings"][0]["reasons"][0]


def test_recheck_cannot_tell_defers():
    p = proposal([cand(1)])

    def recheck(x):
        return {"result": "cannot_tell", "reason": "HTTP 429", "http_status": 429, "title": None, "url": None, "verdict": None}
    out = G.decide(p, approve(p), now=T0, newer_run=None, recheck=recheck, paused=False)
    assert out["decision"] == "defer"


def test_empty_approved_proposal_acts_on_nothing():
    p = proposal([])
    out = G.decide(p, approve(p), now=T0, newer_run=None, recheck=live, paused=False)
    assert out["decision"] == "act" and out["postings"] == []


# ------------------------------------------------------------------ REGISTER.md: PAUSE
def test_paused_gate_does_nothing():
    p = proposal([cand(1)])
    called = []
    out = G.decide(p, approve(p), now=T0, newer_run=None, recheck=lambda x: called.append(x), paused=True)
    assert out["decision"] == "paused" and called == []
