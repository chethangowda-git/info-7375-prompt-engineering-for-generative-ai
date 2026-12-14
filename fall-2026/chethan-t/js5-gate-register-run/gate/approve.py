"""`python3 -m gate.approve <proposal> --approver "Chethan" --fingerprint <sha256> [--refuse --reason "..."]`

Chethan's approval record (APPROVAL.md section 2): he types his name and the fingerprint of the
proposal he reviewed. The record is appended to state/approvals/<id>.jsonl (append-only; the gate
reads the last line). If the typed fingerprint is not the proposal's fingerprint, nothing is written.

The name is recorded as typed; the gate (gate.check) decides whether it is Chethan. This command
cannot mark an approval SIMULATED: only the labeled demos do that. The gate refuses a SIMULATED
approval on a proposal whose label is not SYNTHETIC, but the label is not part of the fingerprint,
so a REAL proposal relabeled SYNTHETIC would let a SIMULATED approval count (review finding 6,
not fixed).
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import core as G
from .check import append_jsonl, approvals_path, root


def main(argv=None):
    ap = argparse.ArgumentParser(description="Record Chethan's approval or refusal of one proposal.")
    ap.add_argument("proposal", help="path to state/proposals/<id>.json")
    ap.add_argument("--approver", required=True, help="type your name")
    ap.add_argument("--fingerprint", required=True, help="the fingerprint you reviewed (from proposal.md)")
    ap.add_argument("--refuse", action="store_true", help="record a refusal instead of an approval")
    ap.add_argument("--reason", default=None)
    a = ap.parse_args(argv)
    path = Path(a.proposal)
    path = path if path.is_absolute() else root() / path
    proposal = json.loads(path.read_text(encoding="utf-8"))
    fp = G.proposal_fingerprint(proposal)
    if proposal.get("fingerprint") != fp:
        print(f"NOT RECORDED: the proposal file was changed after it was built (stored {proposal.get('fingerprint')}, "
              f"contents give {fp}).")
        return 2
    if a.fingerprint.strip().lower() != fp:
        print(f"NOT RECORDED: you typed {a.fingerprint}, but this proposal's fingerprint is {fp}. "
              "Re-read the proposal; your yes or no must name what is on file.")
        return 2
    rec = G.make_approval(proposal, approver=a.approver, fingerprint=fp, now=datetime.now(timezone.utc),
                          decision="refuse" if a.refuse else "approve", reason=a.reason)
    append_jsonl(approvals_path(proposal["proposal_id"]), rec)
    print(json.dumps(rec, indent=2, ensure_ascii=False))
    print(f"\nRecorded. Next: python3 -m gate.check {path.relative_to(root()) if path.is_relative_to(root()) else path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
