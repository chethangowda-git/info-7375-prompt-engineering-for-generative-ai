"""`python3 -m gate.run --label LABEL`: one real run of the JS4 agent, gated. Tests: ../tests/test_gated_run_cli.py.

Differences from JS4's `python3 -m agent.run` (agent/ is JS4's code, copied unchanged):
  0  refuses to start if the PAUSE file exists (REGISTER.md "Owners")
  2  each board response is redacted (gate/redact.py) BEFORE it is saved or filtered (REGISTER.md "Never")
  7  builds the proposal (APPROVAL.md section 1) from the run's trace and checks, with its fingerprint,
     writes it to state/proposals/<run_id>.json and runs/<run_id>/proposal.md. It never approves.
No premortem trigger here: JS4's memory race is not part of JS5.
"""

import argparse
import json
import sys
from pathlib import Path

from agent import budget as BG
from agent import boards as B
from agent import fetch, policy
from agent import run as R
from . import core as G
from . import redact
from .pause import refuse_if_paused
from .report import render_proposal

flt = R.flt


class GatedRun(R.Run):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.redactions = {}

    def fetch_watcher(self, w):
        """JS4's fetch_watcher with one change: the response is redacted before it is written or parsed."""
        for name in R.WATCHERS[w]:
            b = self.cfg[name]
            try:
                attempt = self.get(b["url"])
            except BG.BudgetExceeded as e:
                attempt = {"fetched_at": R.utc(), "error": str(e)}
            if "body" in attempt:
                attempt["body"], counts = redact.redact(attempt["body"])
                with self.lock:
                    self.redactions[name] = dict(counts)
            raw = R.ROOT / "jobs" / "raw" / f"{name}-{self.run_id}.json"
            policy.check_write(raw)
            raw.parent.mkdir(parents=True, exist_ok=True)
            with open(raw, "x", encoding="utf-8") as f:
                json.dump({"board": name, "url": b["url"], "run_at": R.utc(self.started), "attempts": [attempt],
                           "redacted": "names after a cue word, emails, phones, recruiter tags removed before saving"},
                          f, indent=2, ensure_ascii=False)
                f.write("\n")
            st = B.board_status(b["ats"], attempt)
            problems = B.posting_problems(b["ats"], st["jobs"]) if st["jobs"] else []
            with self.lock:
                self.boards[name] = {"watcher": w, "platform": b["ats"], "list_url": b["url"],
                                     "fetched_at": attempt["fetched_at"], "raw_file": str(raw.relative_to(R.ROOT)),
                                     "status": st["status"], "reason": st["reason"], "count": st["count"],
                                     "total": st["total"], "problems": problems, "jobs": st["jobs"]}

    # ------------------------------------------------------------------ step 7: the proposal
    def candidates(self):
        checks = {(c["key"], c["claim"]): c["result"] for c in self.check_rows}
        out = []
        for r in self.trace:
            sc = r.get("score") or {}
            out.append({"board": r["board"], "platform": r["platform"], "id": r["id"], "title": r["title"],
                        "url": r["_p"]["url"], "verdict": r["verdict"], "failed_checks": r["failed_checks"],
                        "cannot_tell_reasons": r["cannot_tell_reasons"],
                        "score": sc.get("fit") if sc.get("ok") else None, "topic_score": flt.topic_score(r["_fres"]),
                        "checks": {m: checks.get((r["key"], m)) for m in G.MUST_KNOW},
                        "text": r["_p"]["description"] or "", "extra": employment_type(r["platform"], r["_job"])})
        return out


def employment_type(platform, job):
    if platform == "lever":
        return str(((job or {}).get("categories") or {}).get("commitment") or "")
    return "; ".join(str(m.get("value")) for m in (job or {}).get("metadata") or []
                     if m.get("name") == "Employment Type" and m.get("value"))


def write_proposal(p):
    root = Path(policy.ROOT)
    path = root / "state" / "proposals" / f"{p['proposal_id']}.json"
    policy.check_write(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8") as f:
        json.dump(p, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return path


def main(argv=None, fetcher=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--label", default="real run")
    a = ap.parse_args(argv)
    if refuse_if_paused("the run"):
        return 3
    root = Path(policy.ROOT)
    run = GatedRun(a.label, False, fetcher=fetcher or fetch.http_fetch, state_dir=root / "state")
    rec = run.run()
    ok = not rec["stopped"] and all(e["result"] == "pass" for e in rec["edges"])
    gate = {"run_id": run.run_id, "paused": False, "redactions": run.redactions, "proposal": None,
            "note": "redaction counts only; the removed values are not stored anywhere"}
    if not rec["stopped"]:
        scope = {"boards": sorted(rec["boards"]), "run_date": rec["started_at"][:10]}
        p = G.build_proposal(proposal_id=run.run_id, run_id=run.run_id, label="REAL", scope=scope,
                             candidates=run.candidates(), built_at=R.utc())
        path = write_proposal(p)
        rel = path.relative_to(root)
        (run.dir / "proposal.md").write_text(render_proposal(p, rel), encoding="utf-8")
        gate["proposal"] = {"path": str(rel), "fingerprint": p["fingerprint"], "counts": p["counts"]}
    R.jdump(run.dir / "gate.json", gate)
    print(json.dumps({"run_id": run.run_id, "stopped": rec["stopped"], "budget": rec["budget"],
                      "edges": [(e["edge"], e["result"]) for e in rec["edges"]], "flags": rec["flags"],
                      "redactions": run.redactions, "proposal": gate["proposal"]}, indent=2))
    return 0 if ok and gate["proposal"] else 1


if __name__ == "__main__":
    sys.exit(main())
