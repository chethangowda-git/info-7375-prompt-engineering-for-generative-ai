"""The approval gate: APPROVAL.md v1, in code. Tests: ../tests/test_gate_core.py.

Section 1  the proposal        build_proposal()
Section 2  the predicate       approval_problems()
Section 3  the fingerprint     fingerprint(), proposal_fingerprint()
Section 4  no / not yet / DSO  decide() (refuse, defer), build_proposal() (defer, escalate)
Section 6  attention budget    ATTENTION, build_proposal()

The gate's only action is writing the approved shortlist to state/approved/. The agent never
applies, emails, messages, or logs in (REGISTER.md "Never").
"""

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone

OWNER = "Chethan"                       # APPROVAL.md section 2: only Chethan can approve
EXPIRY = timedelta(hours=24)            # section 1: 24 hours after approval (or the next run)
ATTENTION = 10                          # section 6: one review covers at most 10 postings
MUST_KNOW = ("location", "work_authorization")      # section 4: the must-know claims
FP_FIELDS = ("board", "id", "title", "url", "verdict")   # section 3: what the fingerprint covers (+ scope)
DSO = "DSO (the school's international student office)"

# Section 4 "Someone else": work-authorization questions Chethan cannot settle himself.
ESCALATE = [
    ("unpaid role (is it OK on OPT?)", re.compile(r"\bunpaid\b", re.I)),
    ("contractor / 1099 role (is it OK on OPT?)",
     re.compile(r"\b(?:independent contractor|contractor (?:role|position)|contract (?:role|position)|1099)\b", re.I)),
    ("employer says it does not use E-Verify (STEM OPT needs E-Verify)",
     re.compile(r"\b(?:does not|do not|doesn't|don't|will not)\s+(?:participate in|use|enroll in)\s+E-?Verify\b", re.I)),
    ("work authorization without sponsorship 'now or in the future' (does that exclude OPT?)",
     re.compile(r"without (?:the need for )?(?:\w+ )?sponsorship,?\s*(?:either )?now or in the future"
                r"|now or in the future[^.]{0,60}sponsorship", re.I)),
]


# ------------------------------------------------------------------ time
def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


# ------------------------------------------------------------------ section 3
def fingerprint(scope, shortlist):
    """SHA-256 of scope + (board, id, title, url, verdict) of every shortlisted posting, sorted by (board, id).
    Scores and rank are not in it: re-scoring the same postings does not void a yes."""
    rows = sorted([[str(p[f]) if p[f] is not None else None for f in FP_FIELDS] for p in shortlist],
                  key=lambda r: (r[0] or "", r[1] or ""))
    payload = {"scope": {"boards": sorted(scope["boards"]), "run_date": scope["run_date"]}, "postings": rows}
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def proposal_fingerprint(proposal):
    """Recomputed from the proposal's contents, never read from its 'fingerprint' field."""
    return fingerprint(proposal["scope"], proposal["shortlist"])


# ------------------------------------------------------------------ section 4 (escalate)
def escalation_reasons(text, extra=""):
    out = []
    for reason, rx in ESCALATE:
        m = rx.search(f"{text or ''}\n{extra or ''}")
        if m:
            out.append({"reason": reason, "quote": m.group(0)})
    return out


# ------------------------------------------------------------------ section 1 + 6
def _rank_key(c):
    score = c.get("score")
    return (-(score if isinstance(score, (int, float)) else -1.0), -(c.get("topic_score") or 0), c["board"], str(c["id"]))


def _brief(c, **extra):
    return {"board": c["board"], "id": str(c["id"]), "title": c["title"], "url": c["url"], **extra}


def build_proposal(*, proposal_id, run_id, label, scope, candidates, built_at):
    """candidates: one dict per posting in the run (see tests/test_gate_core.py cand()).
    Shortlist = filter-relevant, both must-know checks pass, no DSO question; top ATTENTION by score."""
    ready, deferred, escalate, skipped = [], [], [], 0
    for c in candidates:
        verdict, failed = c["verdict"], list(c.get("failed_checks") or [])
        if verdict == "relevant" or (verdict == "rejected" and failed == [5]):
            why = escalation_reasons(c.get("text"), c.get("extra"))
            if why:
                escalate.append(_brief(c, verdict=verdict, to=DSO, why=why))
                continue
        if verdict == "relevant":
            unknown = [m for m in MUST_KNOW if (c.get("checks") or {}).get(m) == "cannot_tell"]
            if unknown:
                deferred.append(_brief(c, reason="not yet: must-know claim is cannot tell: " + ", ".join(unknown)))
            else:
                ready.append(c)
        elif verdict == "cannot_tell" and not failed:
            why = "; ".join(map(str, c.get("cannot_tell_reasons") or [])) or "no reason given"
            deferred.append(_brief(c, reason=f"not yet: the filter cannot tell: {why}"))
        else:
            skipped += 1
    ready.sort(key=_rank_key)
    shortlist = [_brief(c, verdict=c["verdict"], score=c.get("score"),
                        score_label=("model judgment (claude -p fit, JS3 scorer B0)" if c.get("score") is not None else None))
                 for c in ready[:ATTENTION]]
    for c in ready[ATTENTION:]:
        deferred.append(_brief(c, reason=f"not yet: attention budget: beyond the {ATTENTION} one review covers; "
                                         "next review, never auto-approved"))
    p = {"proposal_id": proposal_id, "label": label, "run_id": run_id, "built_at": built_at,
         "scope": {"boards": sorted(scope["boards"]), "run_date": scope["run_date"]},
         "shortlist": shortlist, "deferred": deferred, "escalate": escalate,
         "counts": {"postings": len(candidates), "shortlist": len(shortlist), "deferred": len(deferred),
                    "escalate": len(escalate), "skipped": skipped}}
    p["fingerprint"] = proposal_fingerprint(p)
    return p


# ------------------------------------------------------------------ section 2
def make_approval(proposal, *, approver, fingerprint, now, simulated=False, simulated_by=None,
                  decision="approve", reason=None):
    return {"proposal_id": proposal["proposal_id"], "decision": decision, "approver": approver,
            "fingerprint": fingerprint, "scope": proposal["scope"], "approved_at": iso(now),
            "expires_at": iso(now + EXPIRY), "simulated": bool(simulated), "simulated_by": simulated_by,
            "reason": reason}


def approval_problems(proposal, approval, *, now, newer_run):
    """-> (status, reasons). status: no_approval | refused | invalid | valid."""
    if approval is None:
        return "no_approval", ["no approval record: waiting for Chethan"]
    if approval.get("decision") == "refuse":
        return "refused", [f"refused by {approval.get('approver')!r} at {approval.get('approved_at')}"
                           + (f": {approval['reason']}" if approval.get("reason") else "")]
    fp = proposal_fingerprint(proposal)
    bad = []
    if proposal.get("fingerprint") != fp:
        bad.append(f"proposal changed after it was built: stored fingerprint {str(proposal.get('fingerprint'))[:12]}…, "
                   f"contents give {fp[:12]}…")
    if approval.get("fingerprint") != fp:
        bad.append(f"fingerprint mismatch: approval covers {str(approval.get('fingerprint'))[:12]}…, "
                   f"proposal is {fp[:12]}…")
    if approval.get("scope") != proposal["scope"]:
        bad.append(f"scope mismatch: approval {approval.get('scope')}, proposal {proposal['scope']}")
    try:
        approved_at = parse(approval["approved_at"])
        if now >= approved_at + EXPIRY:
            bad.append(f"expired: approved {approval['approved_at']}, 24 hours passed at {iso(approved_at + EXPIRY)}")
    except (KeyError, TypeError, ValueError):
        bad.append("approval has no readable approved_at time")
    if newer_run:
        bad.append(f"expired: a newer run exists ({newer_run})")
    if str(approval.get("approver") or "").strip().casefold() != OWNER.casefold():
        bad.append(f"approver is not Chethan: {approval.get('approver')!r}")
    if approval.get("simulated") and proposal.get("label") != "SYNTHETIC":
        bad.append("a SIMULATED approval never counts on a real proposal")
    return ("invalid", bad) if bad else ("valid", [])


# ------------------------------------------------------------------ section 4 (refuse / defer) + act
def decide(proposal, approval, *, now, newer_run, recheck, paused):
    """recheck(posting) -> {"result": live|gone|cannot_tell, "reason", "http_status", "title", "url", "verdict"}.
    Called only when the approval is valid, once per shortlisted posting, BEFORE acting."""
    base = {"proposal_id": proposal.get("proposal_id"), "fingerprint": proposal_fingerprint(proposal),
            "decided_at": iso(now), "postings": []}
    if paused:
        return {**base, "decision": "paused", "reasons": ["PAUSE file present: the agent refuses to run"]}
    status, reasons = approval_problems(proposal, approval, now=now, newer_run=newer_run)
    if status == "no_approval":
        return {**base, "decision": "not_approved", "reasons": reasons}
    if status in ("refused", "invalid"):
        return {**base, "decision": "refuse", "reasons": reasons}
    rows = []
    for p in proposal["shortlist"]:
        r = recheck(p)
        row = {"board": p["board"], "id": p["id"], "title": p["title"], "recheck": r}
        refuse = []
        if r["result"] == "gone":
            refuse.append(f"gone: {r['reason']}")
        elif r["result"] == "live":
            diffs = [f"{f} {p[f]!r} -> {r.get(f)!r}" for f in ("title", "url", "verdict") if r.get(f) != p[f]]
            if diffs:
                refuse.append("changed since the proposal: " + "; ".join(diffs))
        # Review finding 1 (APPROVAL.md section 4, "a shortlisted posting fails a check"): a posting the
        # filter rejected, in the proposal or in today's re-check, is refused even if live and unchanged.
        if p["verdict"] == "rejected" or r.get("verdict") == "rejected":
            refuse.append(f"filter verdict is rejected (proposal: {p['verdict']}, re-check: {r.get('verdict')}): "
                          "a shortlisted posting fails a check")
        if refuse:
            row.update(decision="refuse", reasons=refuse)
        elif r["result"] == "live":
            row.update(decision="act", reasons=[r["reason"]])
        else:
            row.update(decision="defer", reasons=[f"not yet: re-check could not tell: {r['reason']}"])
        rows.append(row)
    if any(r["decision"] == "refuse" for r in rows):
        decision = "refuse"
        reasons = [f"{r['board']} {r['id']}: {r['reasons'][0]}" for r in rows if r["decision"] == "refuse"]
    elif any(r["decision"] == "defer" for r in rows):
        decision, reasons = "defer", [f"{r['board']} {r['id']}: {r['reasons'][0]}" for r in rows if r["decision"] == "defer"]
    else:
        decision, reasons = "act", ["approval valid and every shortlisted posting re-checked live and unchanged"]
    return {**base, "decision": decision, "reasons": reasons, "postings": rows}
