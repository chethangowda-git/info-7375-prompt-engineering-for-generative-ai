"""The gated run and the command line, offline. Written before gate/run.py, gate/approve.py, gate/check.py.

Board responses here are SYNTHETIC: one Greenhouse posting that passes the filter, carrying a
made-up recruiter tag, email and phone, one Lever posting that does not, and an empty ATLAS SP board.
"""

import json
import shutil
from pathlib import Path

import pytest

from agent import policy
from agent import run as R
from gate import approve as A
from gate import check as C
from gate import evaluate as E
from gate import pause as P
from gate import run as GR

HUB_JOB = {"id": 900001, "title": "Software Engineer", "absolute_url": "https://example.invalid/hub/900001",
           "location": {"name": "Boston, MA"}, "offices": [{"name": "Boston", "location": "Boston, MA, United States"}],
           "first_published": "2026-12-10T12:00:00-05:00", "updated_at": "2026-12-10T12:00:00-05:00",
           "content": "&lt;p&gt;Build UI with Angular and TypeScript. Questions: recruiting@example.com or "
                      "617-555-0142. Recruiter: Jane Doe #LI-JD1&lt;/p&gt;", "metadata": []}
LEVER_JOB = {"id": "11111111-2222-3333-4444-555555555555", "text": "Account Executive",
             "hostedUrl": "https://example.invalid/lever/1", "categories": {"location": "Miami, Florida, United States"},
             "country": "US", "createdAt": 1765000000000, "descriptionPlain": "Sell things. #LI-Hyb",
             "lists": [], "additionalPlain": ""}


class FakeWeb:
    def __init__(self, gone=()):
        self.calls, self.gone = [], set(gone)

    def __call__(self, url, timeout):
        policy.check_host(url)
        self.calls.append(url)
        if url.startswith("https://boards-api.greenhouse.io/v1/boards/atlassp/jobs?"):
            return 200, {"jobs": [], "meta": {"total": 0}}
        if url.startswith("https://boards-api.greenhouse.io/v1/boards/hubspotjobs/jobs?"):
            return 200, {"jobs": [HUB_JOB], "meta": {"total": 1}}
        if url.startswith("https://api.lever.co/v0/postings/analyticpartners?"):
            return 200, [LEVER_JOB]
        pid = url.rsplit("/", 1)[1]
        if pid in self.gone:
            return 404, {"status": 404}
        if pid == str(HUB_JOB["id"]):
            return 200, HUB_JOB
        if pid == LEVER_JOB["id"]:
            return 200, LEVER_JOB
        return 404, {"status": 404}


@pytest.fixture
def root(tmp_path, monkeypatch):
    (tmp_path / "config").mkdir()
    shutil.copy(Path(R.ROOT) / "config" / "boards.json", tmp_path / "config" / "boards.json")
    monkeypatch.setattr(R, "ROOT", tmp_path)
    monkeypatch.setattr(policy, "ROOT", tmp_path)
    monkeypatch.setattr(R, "POLITE_DELAY_S", 0)
    monkeypatch.setattr(R.Run, "score", lambda self, row: {"ok": True, "fit": 0.7, "reason": "offline test",
                                                           "config": "B0", "label": "model judgment"})
    return tmp_path


def run_once(root, web):
    assert GR.main(["--label", "offline gated run"], fetcher=web) == 0
    [run_dir] = [d for d in (root / "runs").iterdir() if d.is_dir()]
    return run_dir


def test_raw_and_trace_are_saved_without_personal_data(root):
    run_dir = run_once(root, FakeWeb())
    raw = (root / "jobs" / "raw").glob("*.json")
    saved = " ".join(f.read_text() for f in raw) + (run_dir / "trace.jsonl").read_text()
    for s in ("recruiting@example.com", "617-555-0142", "Jane Doe", "#LI-JD1"):
        assert s not in saved
    assert "#LI-Hyb" in saved                                    # not a person: kept
    gate = json.loads((run_dir / "gate.json").read_text())
    assert gate["redactions"]["hubspotjobs"] == {"email": 1, "phone": 1, "name": 1, "recruiter_tag": 1}


def test_run_builds_a_real_proposal_and_never_approves_it(root):
    run_dir = run_once(root, FakeWeb())
    rid = run_dir.name
    p = json.loads((root / "state" / "proposals" / f"{rid}.json").read_text())
    assert p["label"] == "REAL" and p["run_id"] == rid
    assert p["scope"] == {"boards": ["analyticpartners", "atlassp", "hubspotjobs"], "run_date": rid[:4] + "-" + rid[4:6] + "-" + rid[6:8]}
    assert [x["id"] for x in p["shortlist"]] == ["900001"]
    assert not (root / "state" / "approvals").exists()
    md = (run_dir / "proposal.md").read_text()
    assert md.startswith("# ") and "## Executive summary" in md and p["fingerprint"] in md


def test_pause_file_stops_the_run_before_anything(root):
    (root / P.PAUSE_NAME).write_text("paused by Chethan\n")
    web = FakeWeb()
    assert GR.main(["--label", "should not run"], fetcher=web) == 3
    assert web.calls == [] and not (root / "runs").exists() and not (root / "jobs").exists()


def test_pause_file_stops_check_and_evaluation(root):
    run_once(root, FakeWeb())
    [prop] = (root / "state" / "proposals").glob("*.json")
    (root / P.PAUSE_NAME).write_text("")
    web = FakeWeb()
    assert C.main([str(prop)], fetcher=web) == 3
    assert E.main([], fetcher=web) == 3
    assert web.calls == []


def test_approve_records_what_chethan_typed_and_check_acts(root):
    run_once(root, FakeWeb())
    [prop] = (root / "state" / "proposals").glob("*.json")
    fp = json.loads(prop.read_text())["fingerprint"]
    assert A.main([str(prop), "--approver", "Chethan", "--fingerprint", fp]) == 0
    [rec] = [json.loads(l) for l in (root / "state" / "approvals" / prop.name.replace(".json", ".jsonl")).read_text().splitlines()]
    assert rec["approver"] == "Chethan" and rec["fingerprint"] == fp and rec["simulated"] is False
    web = FakeWeb()
    assert C.main([str(prop)], fetcher=web) == 0
    assert any(u.endswith("/jobs/900001") for u in web.calls)          # re-checked through the board API
    assert (root / "state" / "approved" / prop.name).exists()


def test_approve_with_a_stale_fingerprint_writes_nothing(root):
    run_once(root, FakeWeb())
    [prop] = (root / "state" / "proposals").glob("*.json")
    assert A.main([str(prop), "--approver", "Chethan", "--fingerprint", "f" * 64]) == 2
    assert not (root / "state" / "approvals").exists()


def test_cli_cannot_mark_an_approval_simulated(root):
    run_once(root, FakeWeb())
    [prop] = (root / "state" / "proposals").glob("*.json")
    with pytest.raises(SystemExit):
        A.main([str(prop), "--approver", "Chethan", "--fingerprint", "0" * 64, "--simulated"])


def test_refuse_is_recorded_and_check_refuses(root):
    run_once(root, FakeWeb())
    [prop] = (root / "state" / "proposals").glob("*.json")
    fp = json.loads(prop.read_text())["fingerprint"]
    assert A.main([str(prop), "--approver", "Chethan", "--fingerprint", fp, "--refuse", "--reason", "not now"]) == 0
    assert C.main([str(prop)], fetcher=FakeWeb()) == 2
    assert not (root / "state" / "approved").exists()


def test_check_refuses_when_an_approved_posting_is_gone(root):
    run_once(root, FakeWeb())
    [prop] = (root / "state" / "proposals").glob("*.json")
    fp = json.loads(prop.read_text())["fingerprint"]
    A.main([str(prop), "--approver", "Chethan", "--fingerprint", fp])
    assert C.main([str(prop)], fetcher=FakeWeb(gone={"900001"})) == 2
    assert not (root / "state" / "approved").exists()


def test_a_newer_run_expires_the_approval(root):
    run_once(root, FakeWeb())
    [prop] = (root / "state" / "proposals").glob("*.json")
    fp = json.loads(prop.read_text())["fingerprint"]
    A.main([str(prop), "--approver", "Chethan", "--fingerprint", fp])
    (root / "runs" / "29991231T000000Z").mkdir()
    assert C.main([str(prop)], fetcher=FakeWeb()) == 2
