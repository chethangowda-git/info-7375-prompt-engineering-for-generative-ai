"""`python3 -m gate.check state/proposals/<id>.json`: the gate decides. Tests: ../tests/test_gated_run_cli.py.

1 refuses to start if the PAUSE file exists                       -> exit 3, nothing fetched or written
2 reads the latest approval record (state/approvals/<id>.jsonl)
3 checks the predicate (APPROVAL.md section 2)                     -> not approved: exit 1; refuse: exit 2
4 re-checks EVERY shortlisted posting through its board API        -> gone / changed: refuse (exit 2);
  (JS4 liveness rules; one GET per posting, within the JS4 budget)    cannot tell: defer (exit 1)
  a posting the filter rejected (in the proposal or on re-check) refuses (exit 2), even if it is live
  and unchanged or the board cannot be reached (review finding 1, fixed Dec 14)
5 only if all pass: writes the approved shortlist to state/approved/<id>.json (the one action; exit 0)
Every decision is appended to state/decisions/<id>.jsonl.
"""

import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from agent import budget as BG
from agent import fetch, js3, liveness, policy
from . import core as G
from . import redact
from .pause import refuse_if_paused

flt = js3.filter_module()
TIMEOUT_S = 30
POLITE_DELAY_S = 0.2
RUN_ID = re.compile(r"^\d{8}T\d{6}Z(?:-\d+)?$")
EXIT = {"act": 0, "not_approved": 1, "defer": 1, "refuse": 2, "paused": 3}


def root():
    return Path(policy.ROOT)


def platforms():
    return {b["name"]: b["ats"] for b in json.loads((root() / "config" / "boards.json").read_text())}


def approvals_path(proposal_id):
    return root() / "state" / "approvals" / f"{proposal_id}.jsonl"


def latest_approval(proposal_id):
    f = approvals_path(proposal_id)
    if not f.exists():
        return None
    lines = [l for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    return json.loads(lines[-1]) if lines else None


def newer_run(run_id):
    runs = root() / "runs"
    later = sorted(d.name for d in runs.iterdir() if d.is_dir() and RUN_ID.match(d.name) and d.name > run_id) \
        if runs.exists() else []
    return later[-1] if later else None


def append_jsonl(path, obj):
    policy.check_write(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def live_recheck(budget, fetcher=None, log=None):
    """The gate's re-check of one shortlisted posting through its board API (JS4 liveness rules).
    When live, the posting is re-read from that response (redacted) and re-filtered, so a title, URL
    or verdict that changed on the board is caught too."""
    fetcher = fetcher or fetch.http_fetch
    plat = platforms()

    def recheck(p):
        platform = plat[p["board"]]
        url = liveness.api_url(platform, p["board"], p["id"])
        at = G.iso(datetime.now(timezone.utc))
        none = {"title": None, "url": None, "verdict": None, "api_url": url, "checked_at": at}
        try:
            budget.spend("network")
        except BG.BudgetExceeded as e:
            out = {"result": "cannot_tell", "reason": f"{e}: not checked", "http_status": None, **none}
        else:
            try:
                code, body = fetcher(url, timeout=TIMEOUT_S)
                err = None
            except Exception as e:                     # PermissionError, TimeoutError, OSError, ValueError
                code, body, err = None, None, f"{type(e).__name__}: {e}"
            time.sleep(POLITE_DELAY_S)
            res = liveness.classify(platform, p["id"], status=code, body=body, error=err)
            out = {**res, **none}
            if res["result"] == "live":
                body, _ = redact.redact(body)
                n = flt.normalize(body, platform, p["board"])
                out.update(title=n["title"], url=n["url"], verdict=flt.evaluate(n)["verdict"])
        if log is not None:
            log.append({"board": p["board"], "id": p["id"], **out})
        return out
    return recheck


def main(argv=None, fetcher=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("proposal", help="path to state/proposals/<id>.json")
    a = ap.parse_args(argv)
    if refuse_if_paused("the gate check"):
        return EXIT["paused"]
    path = Path(a.proposal)
    path = path if path.is_absolute() else root() / path
    proposal = json.loads(path.read_text(encoding="utf-8"))
    approval = latest_approval(proposal["proposal_id"])
    budget = BG.Budget()
    out = G.decide(proposal, approval, now=datetime.now(timezone.utc), newer_run=newer_run(proposal["run_id"]),
                   recheck=live_recheck(budget, fetcher), paused=False)
    out["budget"] = budget.report()
    out["approval"] = approval
    append_jsonl(root() / "state" / "decisions" / f"{proposal['proposal_id']}.jsonl", out)
    if out["decision"] == "act":
        approved = root() / "state" / "approved" / path.name
        policy.check_write(approved)
        approved.parent.mkdir(parents=True, exist_ok=True)
        approved.write_text(json.dumps({"proposal": proposal, "approval": approval, "decision": out},
                                       indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("proposal_id", "decision", "reasons", "budget")}, indent=2, ensure_ascii=False))
    return EXIT[out["decision"]]


if __name__ == "__main__":
    sys.exit(main())
