"""Labeled demos. Tests: ../tests/test_demos.py.

`python3 -m gate.demos changed-posting`      offline. A SYNTHETIC shortlist of 3 made-up postings gets a
                                              SIMULATED approval; the gate acts. Then one posting's title
                                              changes, the proposal is rebuilt, and the old approval is
                                              refused (fingerprint mismatch). -> demos/changed-posting/
`python3 -m gate.demos controlled-failure`   network. A SYNTHETIC shortlist holding the dead HubSpot
                                              5831802 and the first 2 live postings of today's real run
                                              gets a SIMULATED approval; the gate re-checks each posting
                                              through the board API before acting. The recovery proposal
                                              (5831802 removed, new fingerprint) is written and left for
                                              Chethan to approve. -> controlled-failure/

A SIMULATED approval is written by this code, not by Chethan. The gate lets one count only on a
proposal labeled SYNTHETIC (gate/core.py approval_problems).
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from agent import budget as BG
from agent import js3, policy
from . import core as G
from .check import append_jsonl, approvals_path, live_recheck, platforms
from .evaluate import saved
from .pause import refuse_if_paused
from .report import _cut, commands, render_proposal

flt = js3.filter_module()
SIM_BY = "Claude Code demo script (SIMULATED approval, not Chethan's)"
DEAD = ("hubspotjobs", "5831802")
RUN_ID = re.compile(r"^\d{8}T\d{6}Z(?:-\d+)?$")


def now():
    return datetime.now(timezone.utc)


def root():
    return Path(policy.ROOT)


def synthetic_proposal(proposal_id, run_id, scope, shortlist):
    p = {"proposal_id": proposal_id, "label": "SYNTHETIC", "run_id": run_id, "built_at": G.iso(now()),
         "scope": {"boards": sorted(scope["boards"]), "run_date": scope["run_date"]},
         "shortlist": [{k: x[k] for k in G.FP_FIELDS} for x in shortlist], "deferred": [], "escalate": [],
         "counts": {"postings": len(shortlist), "shortlist": len(shortlist), "deferred": 0, "escalate": 0, "skipped": 0}}
    p["fingerprint"] = G.proposal_fingerprint(p)
    return p


def write_json(path, obj, exclusive=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x" if exclusive else "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


# ------------------------------------------------------------------ demo 1
def changed_posting():
    t = now()
    scope = {"boards": ["analyticpartners", "atlassp", "hubspotjobs"], "run_date": t.strftime("%Y-%m-%d")}
    shortlist = [{"board": "hubspotjobs", "id": f"SYNTHETIC-{i}", "title": title, "url": f"https://example.invalid/jobs/{i}",
                  "verdict": "relevant"} for i, title in
                 ((1, "Software Engineer, Frontend"), (2, "Software Engineer II"), (3, "Full Stack Engineer"))]
    before = synthetic_proposal("SYNTHETIC-changed-posting", "SYNTHETIC", scope, shortlist)
    yes = G.make_approval(before, approver="Chethan", fingerprint=before["fingerprint"], now=t,
                          simulated=True, simulated_by=SIM_BY)

    def recheck(p):                       # SYNTHETIC postings: the "board" answers with what the proposal says
        return {"result": "live", "reason": "SYNTHETIC: no board API call", "http_status": None,
                "title": p["title"], "url": p["url"], "verdict": p["verdict"]}
    d1 = G.decide(before, yes, now=t, newer_run=None, recheck=recheck, paused=False)
    changed = [dict(x) for x in shortlist]
    changed[1]["title"] = "Software Engineer II (now: Account Executive)"
    after = synthetic_proposal("SYNTHETIC-changed-posting", "SYNTHETIC", scope, changed)
    d2 = G.decide(after, yes, now=t, newer_run=None, recheck=recheck, paused=False)
    res = {"label": "SYNTHETIC shortlist, SIMULATED approval", "ran_at": G.iso(t), "approval": yes,
           "before": {"proposal": before, "fingerprint": before["fingerprint"], "decision": d1["decision"], "reasons": d1["reasons"]},
           "change": {"posting": "SYNTHETIC-2", "field": "title", "from": shortlist[1]["title"], "to": changed[1]["title"]},
           "after": {"proposal": after, "fingerprint": after["fingerprint"], "decision": d2["decision"], "reasons": d2["reasons"]}}
    out = root() / "demos" / "changed-posting"
    write_json(out / "result.json", res)
    (out / "RESULT.md").write_text(render_changed(res), encoding="utf-8")
    return res


def render_changed(r):
    b, a, c = r["before"], r["after"], r["change"]
    return "\n".join([
        "# Demo: one posting changes, the old approval is refused (SYNTHETIC, SIMULATED)", "", "## Executive summary", "",
        "This demo shows that a yes covers exactly the shortlist it was given. A made-up shortlist of three postings "
        "was approved by a simulated approval (written by the demo script, not by Chethan), and the gate acted. Then "
        "one posting's title changed and the shortlist was rebuilt. The same approval was refused, because the "
        "fingerprint of the new shortlist is different.", "",
        f"- Before the change: **{b['decision']}**.",
        f"- After changing one title: **{a['decision']}**: {a['reasons'][0]}", "",
        "Every posting here is SYNTHETIC and the approval is SIMULATED. No board was contacted.", "",
        "## Run record", "", "| | |", "|---|---|", f"| Ran (UTC) | {r['ran_at']} |",
        "| Command | `python3 -m gate.demos changed-posting` |",
        f"| Approval | SIMULATED, approver field {r['approval']['approver']!r}, simulated_by {r['approval']['simulated_by']!r} |",
        f"| Approved fingerprint | `{b['fingerprint']}` |",
        f"| Change | {c['posting']} {c['field']}: {c['from']!r} → {c['to']!r} |",
        f"| New fingerprint | `{a['fingerprint']}` |",
        f"| Decision before / after | {b['decision']} / {a['decision']} |", "",
        "## Reasons the gate gave after the change", ""] + [f"- {x}" for x in a["reasons"]] + [""])


# ------------------------------------------------------------------ demo 2: controlled failure
def controlled_failure(*, shortlist, scope, run_id, fetcher=None):
    t = now()
    pid = f"SYNTHETIC-controlled-failure-{run_id}"
    prop = synthetic_proposal(pid, run_id, scope, shortlist)
    ppath = root() / "state" / "proposals" / f"{pid}.json"
    policy.check_write(ppath)
    write_json(ppath, prop, exclusive=True)
    sim = G.make_approval(prop, approver="Chethan", fingerprint=prop["fingerprint"], now=t, simulated=True,
                          simulated_by=SIM_BY + " for the controlled failure")
    append_jsonl(approvals_path(pid), sim)
    budget, log = BG.Budget(), []
    d = G.decide(prop, sim, now=now(), newer_run=None, recheck=live_recheck(budget, fetcher, log), paused=False)
    d["budget"] = budget.report()
    append_jsonl(root() / "state" / "decisions" / f"{pid}.jsonl", d)
    refused = {p["id"] for p in d["postings"] if p["decision"] == "refuse"}
    rid = f"SYNTHETIC-recovery-{run_id}"
    rec = synthetic_proposal(rid, run_id, scope, [x for x in shortlist if x["id"] not in refused])
    rpath = root() / "state" / "proposals" / f"{rid}.json"
    policy.check_write(rpath)
    write_json(rpath, rec, exclusive=True)
    rel = rpath.relative_to(root())
    res = {"label": "SYNTHETIC shortlist, SIMULATED approval", "ran_at": G.iso(t), "proposal": prop,
           "simulated_approval": sim, "decision": d, "recheck_log": log,
           "recovery": {"proposal_id": rid, "path": str(rel), "fingerprint": rec["fingerprint"],
                        "removed": sorted(refused), "shortlist": rec["shortlist"], "approval": None,
                        "note": "re-approval left for Chethan"}}
    out = root() / "controlled-failure"
    write_json(out / "result.json", res)
    (out / "RESULT.md").write_text(render_failure(res), encoding="utf-8")
    (out / "recovery-proposal.md").write_text(render_proposal(rec, rel), encoding="utf-8")
    return res


def render_failure(r):
    d, rec, p = r["decision"], r["recovery"], r["proposal"]
    L = ["# Controlled failure: a dead posting on an approved shortlist (SYNTHETIC, SIMULATED)", "",
         "## Executive summary", "",
         "This records a failure triggered on purpose. A hand-made shortlist was given a simulated approval (written "
         "by the demo script, not by Chethan). One posting on it, HubSpot 5831802, had been gone since Dec 4. Before "
         "acting, the gate asked the board, posting by posting, whether each one still exists.", "",
         f"- The gate's decision: **{d['decision']}**.",
         f"- Refused posting(s): {', '.join(rec['removed']) or 'none'}.",
         f"- The recovery shortlist (the dead posting removed) has a new fingerprint and is **waiting for Chethan**; "
         "nothing was approved for it.", "",
         "The shortlist is SYNTHETIC (chosen by the demo's rule, not by the filter) and the approval is SIMULATED. The "
         "board answers are real.", "",
         "## Run record", "", "| | |", "|---|---|", f"| Ran (UTC) | {r['ran_at']} |",
         "| Command | `python3 -m gate.demos controlled-failure` |",
         f"| Proposal | {p['proposal_id']} (SYNTHETIC), fingerprint `{p['fingerprint']}` |",
         f"| Scope | boards {', '.join(p['scope']['boards'])}; run date {p['scope']['run_date']} |",
         f"| Approval | SIMULATED, simulated_by {r['simulated_approval']['simulated_by']!r} |",
         f"| Budget used | network {d['budget']['network']}, claude {d['budget']['claude']} |", "",
         "## Re-check of each posting through the board API", "",
         "| Board | Id | Title on the shortlist | API URL | HTTP | Result | Gate |", "|---|---|---|---|---:|---|---|"]
    by = {(x["board"], x["id"]): x for x in r["recheck_log"]}
    for x in d["postings"]:
        rc = by.get((x["board"], x["id"]), {})
        L.append(f"| {x['board']} | {x['id']} | {_cut(x['title'])} | {rc.get('api_url')} | {rc.get('http_status')} | "
                 f"{rc.get('result')}: {rc.get('reason')} | **{x['decision']}**: {x['reasons'][0]} |")
    L += ["", "## Recovery (prepared, not approved)", "",
          f"- Proposal: `{rec['path']}` (SYNTHETIC), shortlist {[x['id'] for x in rec['shortlist']]}",
          f"- New fingerprint: `{rec['fingerprint']}`", "", "What Chethan types to approve or refuse it:", ""]
    L += commands(rec["path"], rec["fingerprint"]) + [""]
    return "\n".join(L)


def default_failure_inputs():
    """Today's real run: its scope, and its first 2 live postings by (board, id); plus the saved 5831802."""
    runs = sorted(d.name for d in (root() / "runs").iterdir() if d.is_dir() and RUN_ID.match(d.name))
    run_id = runs[-1]
    real = json.loads((root() / "state" / "proposals" / f"{run_id}.json").read_text())
    live = {(x["board"], x["id"]) for x in map(json.loads, (root() / "runs" / run_id / "liveness.jsonl").read_text().splitlines())
            if x["result"] == "live"}
    trace = [json.loads(l) for l in (root() / "runs" / run_id / "trace.jsonl").read_text().splitlines()]
    raw = {}
    for b in {t["board"] for t in trace}:
        body = json.loads((root() / "jobs" / "raw" / f"{b}-{run_id}.json").read_text())["attempts"][-1]["body"]
        raw[b] = {str(j["id"]): j for j in (body["jobs"] if isinstance(body, dict) else body)}
    plat = platforms()
    picks = []
    for t in sorted(trace, key=lambda t: (t["board"], t["id"])):
        if (t["board"], t["id"]) in live and len(picks) < 2:
            n = flt.normalize(raw[t["board"]][t["id"]], plat[t["board"]], t["board"])
            picks.append({"board": t["board"], "id": t["id"], "title": n["title"], "url": n["url"], "verdict": t["verdict"]})
    job, _ = saved(*DEAD)
    n = flt.normalize(job, "greenhouse", DEAD[0])
    dead = {"board": DEAD[0], "id": DEAD[1], "title": n["title"], "url": n["url"], "verdict": flt.evaluate(n)["verdict"]}
    return {"shortlist": [dead] + picks, "scope": real["scope"], "run_id": run_id}


def main(argv=None, fetcher=None):
    ap = argparse.ArgumentParser(description="Labeled demos (SYNTHETIC / SIMULATED).")
    ap.add_argument("demo", choices=["changed-posting", "controlled-failure"])
    a = ap.parse_args(argv)
    if refuse_if_paused(f"the {a.demo} demo"):
        return 3
    if a.demo == "changed-posting":
        r = changed_posting()
        print(json.dumps({"before": r["before"]["decision"], "after": r["after"]["decision"],
                          "reasons": r["after"]["reasons"]}, indent=2))
        return 0
    r = controlled_failure(**default_failure_inputs(), fetcher=fetcher)
    print(json.dumps({"decision": r["decision"]["decision"], "reasons": r["decision"]["reasons"],
                      "recovery": r["recovery"]["path"], "recovery_fingerprint": r["recovery"]["fingerprint"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
