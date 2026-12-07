"""Shared memory with a revision rule (PLAN.md section 7 and v1.1 "Saves").

state/seen.json        the current memory, with an integer "version"
state/versions/vNNNN.json  every saved version, never overwritten
state/writes.log       one JSON line per write attempt, accepted or rejected
state/.lock            flock'd around every read-compare-write (review #3)

Rule: a save names the version it was built from ("expected"). Under the lock, the
version on disk ("found") must equal it, or the save is rejected (StaleWrite), logged,
and nothing is written. save_with_merge() re-reads the version right before saving;
if it changed, or the save is rejected, it reloads and merges once. A second
conflict is refused.
"""

import copy
import fcntl
import json
import os
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from . import policy

SCHEMA = "js4-seen/1"


class StaleWrite(Exception):
    def __init__(self, expected, found, writer):
        super().__init__(f"stale write by {writer}: built from version {expected}, file is at version {found}")
        self.expected, self.found, self.writer = expected, found, writer


class CorruptState(Exception):
    pass


def utcnow():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def empty_doc():
    return {"schema": SCHEMA, "version": 0, "saved_at": None, "saved_by": None, "boards": {}, "postings": {}}


def record_key(platform, board, pid):
    return f"{platform}:{board}:{pid}"


def _paths(state_dir):
    d = Path(state_dir)
    return d / "seen.json", d / "versions", d / "writes.log", d / ".lock"


def _check_write(path):
    """Enforce policy only for the real agent folder; tests use tmp folders."""
    try:
        Path(path).resolve().relative_to(Path(policy.ROOT).resolve())
    except ValueError:
        return
    policy.check_write(path)


@contextmanager
def _locked(state_dir):
    lock = _paths(state_dir)[3]
    _check_write(lock)                        # refuse BEFORE creating any folder or file
    Path(state_dir).mkdir(parents=True, exist_ok=True)
    with open(lock, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def _log(state_dir, rec):
    path = _paths(state_dir)[2]
    _check_write(path)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def read_log(state_dir):
    path = _paths(state_dir)[2]
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _read(seen):
    try:
        doc = json.loads(seen.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise CorruptState(f"{seen} does not parse: {type(e).__name__}: {e}") from e
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA or not isinstance(doc.get("version"), int):
        raise CorruptState(f"{seen} is not a {SCHEMA} file with an integer version")
    return doc


def _write_version(state_dir, doc):
    seen, versions, _, _ = _paths(state_dir)
    versions.mkdir(parents=True, exist_ok=True)
    vpath = versions / f"v{doc['version']:04d}.json"
    text = json.dumps(doc, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    _check_write(vpath)
    with open(vpath, "x", encoding="utf-8") as f:   # a kept version is never overwritten
        f.write(text)
    tmp = seen.with_suffix(".json.tmp")
    _check_write(tmp)
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, seen)                            # atomic swap


def load(state_dir, writer="load", now=None):
    """Return (doc, version). The first run creates the state at version 0 (v1.1, #5).
    A file that exists but does not parse raises CorruptState and is left untouched."""
    seen = _paths(state_dir)[0]
    with _locked(state_dir):
        if not seen.exists():
            doc = empty_doc()
            doc["saved_at"], doc["saved_by"] = now or utcnow(), writer
            _write_version(state_dir, doc)
            _log(state_dir, {"at": now or utcnow(), "writer": writer, "attempt": "create", "expected": None,
                             "found": None, "result": "accepted", "version_after": 0})
        doc = _read(seen)
    return copy.deepcopy(doc), doc["version"]


def current_version(state_dir):
    with _locked(state_dir):
        return _read(_paths(state_dir)[0])["version"]


def save(state_dir, doc, expected, writer, now=None, note=None):
    """Compare-and-swap. Accepted -> returns the new version. Stale -> logs and raises StaleWrite."""
    seen = _paths(state_dir)[0]
    with _locked(state_dir):
        found = _read(seen)["version"]
        entry = {"at": now or utcnow(), "writer": writer, "attempt": "save", "expected": expected, "found": found}
        if note:
            entry["note"] = note
        if found != expected:
            _log(state_dir, {**entry, "result": "rejected", "version_after": found})
            raise StaleWrite(expected, found, writer)
        new = copy.deepcopy(doc)
        new.update({"schema": SCHEMA, "version": expected + 1, "saved_at": now or utcnow(), "saved_by": writer})
        _write_version(state_dir, new)
        _log(state_dir, {**entry, "result": "accepted", "version_after": expected + 1})
        return expected + 1


def apply_delta(base, delta):
    """Replace everything belonging to the delta's boards; leave other boards untouched."""
    out = copy.deepcopy(base)
    mine = set(delta["boards"])
    out["postings"] = {k: v for k, v in out.get("postings", {}).items() if v.get("board") not in mine}
    out["postings"].update(copy.deepcopy(delta["postings"]))
    out.setdefault("boards", {}).update(copy.deepcopy(delta["boards"]))
    return out


def save_with_merge(state_dir, read_doc, read_version, delta, writer, before_save=None, before_retry=None, now=None):
    """v1.1: re-read the version right before saving; if it changed, reload and merge once.
    If the save is still rejected, reload and merge once (if not already merged), else refuse.
    before_save / before_retry are hooks used only to trigger the premortem race on purpose."""
    merged = False
    doc, expected = read_doc, read_version
    found = current_version(state_dir)
    if found != expected:
        _log(state_dir, {"at": now or utcnow(), "writer": writer, "attempt": "reread", "expected": expected,
                         "found": found, "result": "changed: reload and merge", "version_after": found})
        doc, expected = load(state_dir, writer=writer, now=now)
        merged = True
    if before_save:
        before_save()
    try:
        v = save(state_dir, apply_delta(doc, delta), expected, writer, now=now)
        return {"version": v, "merged": merged}
    except StaleWrite:
        if merged:
            raise                                    # already merged once: refuse
    doc, expected = load(state_dir, writer=writer, now=now)
    if before_retry:
        before_retry()
    v = save(state_dir, apply_delta(doc, delta), expected, writer, now=now, note="merge after stale write")
    return {"version": v, "merged": True}
