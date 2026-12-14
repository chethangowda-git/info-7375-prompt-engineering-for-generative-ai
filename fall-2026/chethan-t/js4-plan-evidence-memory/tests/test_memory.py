"""Shared memory with a revision rule (PLAN.md section 7, v1.1 saves; review #1-3, #5, #19, #20)."""

import json

import pytest

from agent import memory

T0 = "2026-11-27T12:00:00Z"


def _rec(board, pid):
    return {"key": f"greenhouse:{board}:{pid}", "board": board, "id": pid}


def _delta(board, *ids):
    return {"boards": {board: {"status": "collected"}},
            "postings": {f"greenhouse:{board}:{i}": _rec(board, i) for i in ids}}


def test_first_load_creates_version_0(tmp_path):
    doc, v = memory.load(tmp_path, writer="test", now=T0)
    assert v == 0 and doc["version"] == 0 and doc["postings"] == {}
    assert (tmp_path / "seen.json").exists()
    assert (tmp_path / "versions" / "v0000.json").exists()
    log = memory.read_log(tmp_path)
    assert log[-1]["attempt"] == "create" and log[-1]["result"] == "accepted" and log[-1]["version_after"] == 0


def test_second_load_reads_existing_without_writing(tmp_path):
    memory.load(tmp_path, writer="test", now=T0)
    n = len(memory.read_log(tmp_path))
    doc, v = memory.load(tmp_path, writer="test", now=T0)
    assert v == 0 and len(memory.read_log(tmp_path)) == n


def test_save_at_expected_version_is_accepted_and_kept(tmp_path):
    doc, v = memory.load(tmp_path, writer="test", now=T0)
    doc["postings"]["k"] = {"x": 1}
    v1 = memory.save(tmp_path, doc, expected=v, writer="A", now=T0)
    assert v1 == 1
    assert json.loads((tmp_path / "seen.json").read_text())["version"] == 1
    kept = json.loads((tmp_path / "versions" / "v0001.json").read_text())
    assert kept["postings"] == {"k": {"x": 1}}
    last = memory.read_log(tmp_path)[-1]
    assert (last["writer"], last["expected"], last["found"], last["result"], last["version_after"]) == ("A", 0, 0, "accepted", 1)


def test_stale_write_is_rejected_and_logged(tmp_path):
    doc, v = memory.load(tmp_path, writer="test", now=T0)
    memory.save(tmp_path, doc, expected=0, writer="A", now=T0)
    before = (tmp_path / "seen.json").read_text()
    with pytest.raises(memory.StaleWrite) as e:
        memory.save(tmp_path, doc, expected=0, writer="B", now=T0)
    assert (e.value.expected, e.value.found) == (0, 1)
    assert (tmp_path / "seen.json").read_text() == before          # nothing overwritten
    last = memory.read_log(tmp_path)[-1]
    assert (last["writer"], last["expected"], last["found"], last["result"]) == ("B", 0, 1, "rejected")
    assert not (tmp_path / "versions" / "v0002.json").exists()


def test_corrupt_state_stops_and_is_not_overwritten(tmp_path):
    (tmp_path / "seen.json").write_text("{not json")
    with pytest.raises(memory.CorruptState):
        memory.load(tmp_path, writer="test", now=T0)
    assert (tmp_path / "seen.json").read_text() == "{not json"


def test_apply_delta_replaces_only_the_watchers_boards(tmp_path):
    base = memory.empty_doc()
    base["postings"] = {"greenhouse:hubspotjobs:1": _rec("hubspotjobs", "1"),
                        "lever:analyticpartners:x": {"board": "analyticpartners", "id": "x"}}
    base["boards"] = {"hubspotjobs": {"status": "collected"}, "analyticpartners": {"status": "collected"}}
    out = memory.apply_delta(base, _delta("hubspotjobs", "2"))
    assert set(out["postings"]) == {"greenhouse:hubspotjobs:2", "lever:analyticpartners:x"}
    assert out["boards"]["analyticpartners"] == {"status": "collected"}
    assert base["postings"].keys() == {"greenhouse:hubspotjobs:1", "lever:analyticpartners:x"}  # input not mutated


# ------------------------------------------------------------------ the premortem (PLAN.md section 9)
def _naive_save(state_dir, doc):
    """What the plan predicts WITHOUT the version rule: last writer wins."""
    (state_dir / "seen.json").write_text(json.dumps(doc))


def test_prediction_holds_without_the_version_rule(tmp_path):
    """Lost update: both watchers read N; the second write silently drops the first."""
    doc, v = memory.load(tmp_path, writer="test", now=T0)
    a = memory.apply_delta(doc, _delta("hubspotjobs", "1", "2"))
    b = memory.apply_delta({**doc, "boards": {"analyticpartners": {}}}, {"boards": {"analyticpartners": {}},
                           "postings": {"lever:analyticpartners:x": {"board": "analyticpartners"}}})
    _naive_save(tmp_path, a)
    _naive_save(tmp_path, b)
    final = json.loads((tmp_path / "seen.json").read_text())
    assert "greenhouse:hubspotjobs:1" not in final["postings"]     # A's update is gone


def test_both_read_N_second_write_rejected_then_merged_once(tmp_path):
    doc, v = memory.load(tmp_path, writer="test", now=T0)
    a_delta = _delta("hubspotjobs", "1", "2")
    b_delta = {"boards": {"analyticpartners": {"status": "collected"}},
               "postings": {"lever:analyticpartners:x": {"board": "analyticpartners", "id": "x"}}}

    # B has read version 0 and re-read it right before saving; A saves in that gap.
    def a_saves_first():
        memory.save_with_merge(tmp_path, doc, v, a_delta, writer="A", now=T0)

    res = memory.save_with_merge(tmp_path, doc, v, b_delta, writer="B", before_save=a_saves_first, now=T0)
    assert res["version"] == 2 and res["merged"] is True
    final = json.loads((tmp_path / "seen.json").read_text())
    assert {"greenhouse:hubspotjobs:1", "greenhouse:hubspotjobs:2", "lever:analyticpartners:x"} == set(final["postings"])
    saves = [r for r in memory.read_log(tmp_path) if r["attempt"] == "save"]
    assert [(r["writer"], r["expected"], r["found"], r["result"]) for r in saves] == [
        ("A", 0, 0, "accepted"), ("B", 0, 1, "rejected"), ("B", 1, 1, "accepted")]
    for n in (0, 1, 2):
        assert (tmp_path / "versions" / f"v{n:04d}.json").exists()


def test_pre_save_reread_sees_change_and_merges_without_a_rejection(tmp_path):
    doc, v = memory.load(tmp_path, writer="test", now=T0)
    memory.save_with_merge(tmp_path, doc, v, _delta("hubspotjobs", "1"), writer="A", now=T0)
    b_delta = {"boards": {"analyticpartners": {}}, "postings": {"lever:analyticpartners:x": {"board": "analyticpartners"}}}
    res = memory.save_with_merge(tmp_path, doc, v, b_delta, writer="B", now=T0)   # B still holds version 0
    assert res["version"] == 2 and res["merged"] is True
    assert "greenhouse:hubspotjobs:1" in json.loads((tmp_path / "seen.json").read_text())["postings"]
    assert not any(r["result"] == "rejected" for r in memory.read_log(tmp_path))


def test_second_conflict_after_merge_is_refused(tmp_path):
    doc, v = memory.load(tmp_path, writer="test", now=T0)
    calls = {"n": 0}

    def someone_else_writes():
        calls["n"] += 1
        d, cur = memory.load(tmp_path, writer="other", now=T0)
        memory.save(tmp_path, d, expected=cur, writer="other", now=T0)

    b_delta = {"boards": {"analyticpartners": {}}, "postings": {"lever:analyticpartners:x": {"board": "analyticpartners"}}}
    with pytest.raises(memory.StaleWrite):
        memory.save_with_merge(tmp_path, doc, v, b_delta, writer="B", before_save=someone_else_writes,
                               before_retry=someone_else_writes, now=T0)
    final = json.loads((tmp_path / "seen.json").read_text())
    assert "lever:analyticpartners:x" not in final["postings"]
    assert [r["result"] for r in memory.read_log(tmp_path)
            if r["writer"] == "B" and r["attempt"] == "save"] == ["rejected", "rejected"]


def test_blocked_folder_is_refused_before_anything_is_created(tmp_path, monkeypatch):
    """Found 2026-11-27: a load into a non-writable folder created folders and a lock file, then was refused."""
    from agent import policy
    monkeypatch.setattr(policy, "ROOT", tmp_path)
    target = tmp_path / "evidence" / "demo" / "state"
    with pytest.raises(PermissionError):
        memory.load(target, writer="t", now=T0)
    assert not (tmp_path / "evidence").exists()
