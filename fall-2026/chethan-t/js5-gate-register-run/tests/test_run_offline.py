"""The whole run, offline: a fake fetcher serves JS3's saved Nov 26 responses (no network).

Run 1: premortem trigger -> A accepted, B rejected (stale), B merged -> version 2.
Run 2 (simulated day 2): HubSpot answers 200 with no jobs (counterexample B) and one Lever
posting is really closed (its own API call answers 404).
"""

import json
import shutil
from pathlib import Path

import pytest

from agent import memory, policy
from agent import run as R

JS3_RAW = Path(__file__).resolve().parents[2] / "js3-filter-tool-score" / "jobs" / "raw"


def _body(board):
    f = sorted(JS3_RAW.glob(f"{board}-20261126T034343Z.json"))[0]
    return json.loads(f.read_text())["attempts"][-1]["body"]


class FakeWeb:
    def __init__(self, empty_hubspot=False, closed_lever=()):
        self.bodies = {b: _body(b) for b in ("atlassp", "hubspotjobs", "analyticpartners")}
        if empty_hubspot:
            self.bodies["hubspotjobs"] = {"jobs": [], "meta": {"total": 0}}
        self.closed = set(closed_lever)
        self.all_jobs = {str(j["id"]): j for j in _body("hubspotjobs")["jobs"]}
        self.all_jobs.update({j["id"]: j for j in _body("analyticpartners")})
        self.calls = []

    def __call__(self, url, timeout):
        policy.check_host(url)
        self.calls.append(url)
        for b in ("atlassp", "hubspotjobs"):
            if url.startswith(f"https://boards-api.greenhouse.io/v1/boards/{b}/jobs?"):
                return 200, self.bodies[b]
        if url.startswith("https://api.lever.co/v0/postings/analyticpartners?"):
            lv = [j for j in self.bodies["analyticpartners"] if j["id"] not in self.closed]
            return 200, lv
        pid = url.rsplit("/", 1)[1]
        if pid in self.closed or pid not in self.all_jobs:
            return 404, {"status": 404}
        return 200, self.all_jobs[pid]


@pytest.fixture
def root(tmp_path, monkeypatch):
    (tmp_path / "config").mkdir()
    shutil.copy(Path(R.ROOT) / "config" / "boards.json", tmp_path / "config" / "boards.json")
    monkeypatch.setattr(R, "ROOT", tmp_path)
    monkeypatch.setattr(policy, "ROOT", tmp_path)
    monkeypatch.setattr(R, "POLITE_DELAY_S", 0)
    monkeypatch.setattr(R.Run, "score", lambda self, row: {"ok": False, "error": "offline test: no claude"})
    return tmp_path


def test_two_offline_runs(root):
    state = root / "state"
    web1 = FakeWeb()
    rec1 = R.Run("offline run 1", premortem=True, fetcher=web1, state_dir=state).run()
    assert rec1["stopped"] is None
    assert [e["result"] for e in rec1["edges"]] == ["pass"] * 6, rec1["edges"]
    saves = [(e["writer"][-9:], e["expected"], e["found"], e["result"]) for e in memory.read_log(state) if e["attempt"] == "save"]
    assert saves == [("watcher A", 0, 0, "accepted"), ("watcher B", 0, 1, "rejected"), ("watcher B", 1, 1, "accepted")]
    doc = json.loads((state / "seen.json").read_text())
    assert doc["version"] == 2 and len(doc["postings"]) == 163           # 141 HubSpot + 22 Lever, none lost
    assert rec1["boards"]["atlassp"]["status"] == "not_confirmed"
    assert all(c["outcome"] == "as expected" for c in rec1["controls"])
    assert (Path(root) / "runs" / rec1["run_id"] / "report.md").exists()

    closed = _body("analyticpartners")[0]["id"]
    web2 = FakeWeb(empty_hubspot=True, closed_lever=[closed])
    rec2 = R.Run("offline run 2", premortem=False, fetcher=web2, state_dir=state).run()
    assert rec2["stopped"] is None and all(e["result"] == "pass" for e in rec2["edges"]), rec2["edges"]
    doc2 = json.loads((state / "seen.json").read_text())
    hub = [r for r in doc2["postings"].values() if r["board"] == "hubspotjobs"]
    assert len(hub) == 141 and all(r["facts"]["status"]["value"] == "live" for r in hub)   # empty board != gone
    assert all(r["facts"]["listed"]["value"] is None for r in hub)
    gone = doc2["postings"][f"lever:analyticpartners:{closed}"]
    assert gone["facts"]["status"]["value"] == "gone" and gone["facts"]["listed"]["value"] is False
    diff = (Path(root) / "runs" / rec2["run_id"] / "diff.md").read_text()
    assert "fresh is not true) (1)" in diff and closed in diff
