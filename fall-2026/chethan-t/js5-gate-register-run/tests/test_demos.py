"""The labeled demos, offline. Written before gate/demos.py exists. Everything here is SYNTHETIC / SIMULATED."""

import json

import pytest

from agent import policy
from gate import demos as D
from gate import pause as P


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setattr(policy, "ROOT", tmp_path)
    return tmp_path


def test_changed_posting_demo_acts_then_refuses_the_old_approval(root):
    res = D.changed_posting()
    assert res["label"] == "SYNTHETIC shortlist, SIMULATED approval"
    assert res["before"]["decision"] == "act"
    assert res["after"]["decision"] == "refuse"
    assert res["before"]["fingerprint"] != res["after"]["fingerprint"]
    assert any("fingerprint mismatch" in r for r in res["after"]["reasons"])
    assert (root / "demos" / "changed-posting" / "RESULT.md").read_text().startswith("# ")


def test_controlled_failure_refuses_the_dead_posting_and_prepares_recovery(root, monkeypatch):
    (root / "config").mkdir()
    (root / "config" / "boards.json").write_text(json.dumps([
        {"name": "hubspotjobs", "ats": "greenhouse", "url": "x"}, {"name": "atlassp", "ats": "greenhouse", "url": "x"},
        {"name": "analyticpartners", "ats": "lever", "url": "x"}]))
    live = {"id": 777, "title": "Software Engineer", "absolute_url": "https://example.invalid/777",
            "location": {"name": "Boston, MA"}, "content": "Angular"}

    def web(url, timeout):
        if url.endswith("/jobs/777"):
            return 200, live
        return 404, {"status": 404}
    shortlist = [{"board": "hubspotjobs", "id": "5831802", "title": "Sales Manager, Small Business",
                  "url": "https://example.invalid/5831802", "verdict": "rejected"},
                 {"board": "hubspotjobs", "id": "777", "title": "Software Engineer",
                  "url": "https://example.invalid/777", "verdict": "relevant"}]
    scope = {"boards": ["analyticpartners", "atlassp", "hubspotjobs"], "run_date": "2026-12-12"}
    res = D.controlled_failure(shortlist=shortlist, scope=scope, run_id="20261212T150000Z", fetcher=web)
    assert res["decision"]["decision"] == "refuse"
    assert [p["id"] for p in res["decision"]["postings"] if p["decision"] == "refuse"] == ["5831802"]
    rec = json.loads((root / "state" / "proposals" / f"{res['recovery']['proposal_id']}.json").read_text())
    assert [x["id"] for x in rec["shortlist"]] == ["777"] and rec["fingerprint"] != res["proposal"]["fingerprint"]
    assert not (root / "state" / "approvals" / f"{rec['proposal_id']}.jsonl").exists()   # re-approval left to Chethan
    [sim] = [json.loads(l) for l in (root / "state" / "approvals" / f"{res['proposal']['proposal_id']}.jsonl").read_text().splitlines()]
    assert sim["simulated"] is True and "SIMULATED" in sim["simulated_by"]


def test_demos_refuse_when_paused(root):
    (root / P.PAUSE_NAME).write_text("")
    assert D.main(["changed-posting"]) == 3
    assert not (root / "demos").exists()
