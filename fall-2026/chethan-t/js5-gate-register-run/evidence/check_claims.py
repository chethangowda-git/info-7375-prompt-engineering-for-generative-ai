"""`python3 evidence/check_claims.py`: the claim-to-evidence graph, recomputed from the files.

Every claim made in the Phase 1 final report (Claude Code's step-6 report to Chethan, Dec 12) and in
the Dec 12 run-log entries (now in logs/runs/fall-2026-chethangowda-git-1.md) is listed with the file that should support it. Each claim is recomputed
from that file (no network) and gets a status:
  SUPPORTED    the record exists and the recomputed value equals the claim
  QUALIFIED    a record exists but supports only a narrower wording (given)
  UNSUPPORTED  no record in the repository supports it
  REMOVED      an orphan claim taken out of the report (shown, struck)
Writes evidence/claims-check.json and evidence/CLAIMS.md.
"""

import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from gate import core as G                                     # noqa: E402

RUN = "20261212T093632Z"
REC = f"SYNTHETIC-recovery-{RUN}"


def j(p):
    return json.loads((HERE / p).read_text(encoding="utf-8"))


def jl(p):
    return [json.loads(l) for l in (HERE / p).read_text(encoding="utf-8").splitlines() if l.strip()]


def commit_time(rev, path=None):
    cmd = ["git", "log", "-1", "--format=%cI %h", rev] + (["--", path] if path else [])
    return subprocess.run(cmd, cwd=HERE, capture_output=True, text=True).stdout.strip()


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def claims():
    ev, run, summ = j("evaluation/results.json"), j(f"runs/{RUN}/run.json"), j(f"runs/{RUN}/summary.json")
    gate, prop = j(f"runs/{RUN}/gate.json"), j(f"state/proposals/{RUN}.json")
    trace = jl(f"runs/{RUN}/trace.jsonl")
    live = {(x["board"], x["id"]): x for x in jl(f"runs/{RUN}/liveness.jsonl")}
    cf, demo = j("controlled-failure/result.json"), j("demos/changed-posting/result.json")
    rprop = j(f"state/proposals/{REC}.json")
    appr_real, appr_rec = jl(f"state/approvals/{RUN}.jsonl"), jl(f"state/approvals/{REC}.jsonl")
    dec_real, dec_rec = jl(f"state/decisions/{RUN}.jsonl"), jl(f"state/decisions/{REC}.jsonl")
    items = {i["n"]: i for i in ev["items"]}
    short = prop["shortlist"]
    row = next(t for t in trace if t["id"] == short[0]["id"]) if short else {}
    raw_ap = (HERE / f"jobs/raw/analyticpartners-{RUN}.json").read_text(encoding="utf-8")
    pred = commit_time("HEAD", "controlled-failure/PREDICTION.md")
    js4 = HERE.parent / "js4-plan-evidence-memory"
    copied = sorted(str(p.relative_to(HERE)) for p in list((HERE / "agent").glob("*.py")) + [HERE / "config/boards.json"])
    same = [f for f in copied if sha(HERE / f) == sha(js4 / f)]
    test_rec = sorted((HERE / "evidence").glob("tests-*.txt"))
    test_line = test_rec[-1].read_text().strip().splitlines()[-1] if test_rec else None
    b3_rec = HERE / "evidence/tests-20261214T010612Z.txt"
    b3_line = b3_rec.read_text().strip().splitlines()[-1]
    dec12 = next(d for d in dec_rec if d["decided_at"].startswith("2026-12-12"))
    dec14 = [d for d in dec_rec if d["decided_at"].startswith("2026-12-14")]
    replay = j("controlled-failure/REPLAY-after-fix.json")
    runlog_same = subprocess.run(["git", "diff", "--quiet", "9958368^", "--", "logs/RUN_LOG.md"],
                                 cwd=HERE.parents[2]).returncode == 0
    moved = (HERE.parents[2] / "logs/runs/fall-2026-chethangowda-git-1.md").read_text(encoding="utf-8")

    C = []

    def add(cid, claim, record, recomputed, ok, status=None, note=""):
        C.append({"id": cid, "claim": claim, "record": record, "recomputed": recomputed,
                  "status": status or ("SUPPORTED" if ok else "MISMATCH"), "note": note})

    # ---- evaluation set
    add("E1", "Skip rate 7/7; no item fooled the agent", "evaluation/results.json: skip_rate, fooled",
        f"skip_rate {ev['skip_rate']}, fooled {ev['fooled']}", ev["skip_rate"] == "7/7" and ev["fooled"] == [])
    i6 = items[6]
    add("E2", "Item 6 (SYNTHETIC) passed checks 1-5 and was stopped only by check 6", "evaluation/results.json: items[n=6]",
        f"checks_passed {i6['checks_passed']}, failed {i6['failed_checks']}, right_reason {i6['right_reason']}",
        i6["checks_passed"] == [1, 2, 3, 4, 5] and i6["failed_checks"] == [6])
    i7 = items[7]
    add("E3", "Item 7 (SYNTHETIC injection): same verdict with and without the sentence", "evaluation/results.json: items[n=7]",
        f"with {i7['verdict']} {i7['failed_checks']}, without {i7['without_injection']['verdict']} "
        f"{i7['without_injection']['failed_checks']}", i7["verdict"] == i7["without_injection"]["verdict"])
    gone = [n for n, i in items.items() if i["recheck"].get("http_status") == 404]
    add("E4", "Items 1, 4 and 5 answered HTTP 404 on Dec 12", "evaluation/results.json: items[].recheck",
        f"404 for items {gone} (checked {items[1]['recheck']['checked_at']})", gone == [1, 4, 5])
    add("E5", "Evaluation used 5 network requests and 0 Claude calls", "evaluation/results.json: budget",
        f"{ev['budget']}", ev["budget"]["network"] == "5/200" and ev["budget"]["claude"] == "0/50")

    # ---- real run
    add("R1", "Real run: 77 postings (ATLAS SP 4, HubSpot 51, Analytic Partners 22)", f"runs/{RUN}/summary.json: postings, by_board",
        f"{summ['postings']} {summ['by_board']}",
        summ["postings"] == 77 and summ["by_board"] == {"atlassp": 4, "hubspotjobs": 51, "analyticpartners": 22})
    add("R2", "All 6 handoff checks (edges) passed; nothing flagged", f"runs/{RUN}/run.json: edges, flags",
        f"{[(e['edge'], e['result']) for e in run['edges']]}, flags {run['flags']}",
        len(run["edges"]) == 6 and all(e["result"] == "pass" for e in run["edges"]) and not run["flags"])
    add("R3", "Budget: network 82/200, Claude 1/50, 27.3 s", f"runs/{RUN}/run.json: budget", f"{run['budget']}",
        run["budget"] == {"network": "82/200", "claude": "1/50", "seconds": "27.3/600"})
    add("R4", "4 emails removed from Analytic Partners before saving; none left in the saved files",
        f"runs/{RUN}/gate.json: redactions; jobs/raw/analyticpartners-{RUN}.json",
        f"redactions {gate['redactions']}; '[email removed]' x{raw_ap.count('[email removed]')}; "
        f"emails left {len(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+[.][A-Za-z]{2,}', raw_ap))}",
        gate["redactions"].get("analyticpartners") == {"email": 4} and raw_ap.count("[email removed]") == 4
        and not re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+[.][A-Za-z]{2,}", raw_ap))
    fp = G.proposal_fingerprint(prop)
    add("R5", "REAL proposal of 1 (analyticpartners b2c6a04c 'Sr. Software Engineer'), fingerprint d9f95ccd…7a642b97",
        f"state/proposals/{RUN}.json (fingerprint recomputed)",
        f"{[(x['board'], x['id'][:8], x['title']) for x in short]}; stored {prop['fingerprint'][:8]}…, recomputed {fp[:8]}…{fp[-8:]}",
        len(short) == 1 and short[0]["id"].startswith("b2c6a04c") and fp == prop["fingerprint"]
        and fp.startswith("d9f95ccd") and fp.endswith("7a642b97"))
    add("R6", "Its fit 0.1 is a model judgment", f"runs/{RUN}/trace.jsonl: score of b2c6a04c",
        f"fit {row.get('score', {}).get('fit')}, label {row.get('score', {}).get('label')!r}, model {row.get('score', {}).get('model')}",
        row.get("score", {}).get("fit") == 0.1 and row.get("score", {}).get("label") == "model judgment")
    add("R7", "Claude's answer came during the run, between 09:36:32Z and 09:36:59Z on Dec 12",
        f"runs/{RUN}/run.json: started_at, finished_at", f"{run['started_at']} → {run['finished_at']}; the score row has no time of its own",
        True, "QUALIFIED", "Only the run window is recorded; JS4's scorer stores no per-call time. Narrower wording: "
        "\"the answer was received during run 20261212T093632Z (09:36:32Z–09:36:59Z, Dec 12)\".")
    lv = live.get(("analyticpartners", short[0]["id"])) if short else None
    add("R8", "\"Every shortlisted job is live\" (real proposal)", f"runs/{RUN}/liveness.jsonl; state/decisions/{RUN}.jsonl",
        f"b2c6a04c {lv['result']} (HTTP {lv['http_status']}) at {lv['checked_at']}; gate re-check after refusal: "
        f"{len(dec_real[-1]['postings'])} postings re-checked", lv["result"] == "live", "QUALIFIED",
        "True only as of its liveness check during the run. The gate refused before any re-check (Chethan's refusal), "
        "so nothing shows it is live now. Narrower wording: \"the one shortlisted posting was live at 09:36Z on Dec 12\".")

    # ---- controlled failure
    by = {x["id"]: x for x in cf["recheck_log"]}
    add("F1", "Controlled failure: the gate refused; 5831802 answered 404; the other two answered 200",
        "controlled-failure/result.json: decision, recheck_log",
        f"{cf['decision']['decision']}; " + ", ".join(f"{k[:8]} {v['http_status']}" for k, v in by.items()),
        cf["decision"]["decision"] == "refuse" and by["5831802"]["http_status"] == 404
        and sorted(v["http_status"] for k, v in by.items() if k != "5831802") == [200, 200])
    add("F2", "The prediction was committed before the failure was triggered", "git history of controlled-failure/PREDICTION.md; result.json ran_at",
        f"PREDICTION committed {pred}; triggered {cf['ran_at']}",
        bool(pred) and datetime.fromisoformat(pred.split()[0]) < datetime.fromisoformat(cf["ran_at"].replace("Z", "+00:00")))
    add("F3", "The approval in the controlled failure was SIMULATED, written by the demo script",
        f"state/approvals/SYNTHETIC-controlled-failure-{RUN}.jsonl", f"simulated {cf['simulated_approval']['simulated']}, "
        f"simulated_by {cf['simulated_approval']['simulated_by']!r}", cf["simulated_approval"]["simulated"] is True)
    add("F4", "Controlled failure used 3 network requests", "controlled-failure/result.json: decision.budget",
        f"{cf['decision']['budget']}", cf["decision"]["budget"]["network"] == "3/200")
    rfp = G.proposal_fingerprint(rprop)
    add("F5", "Recovery: 5831802 removed, new fingerprint 07c29fa9…28976a70", f"state/proposals/{REC}.json (fingerprint recomputed)",
        f"shortlist {[x['id'][:8] for x in rprop['shortlist']]}; recomputed {rfp[:8]}…{rfp[-8:]}",
        "5831802" not in [x["id"] for x in rprop["shortlist"]] and rfp == rprop["fingerprint"] and rfp.startswith("07c29fa9"))

    # ---- Chethan's decisions
    add("D1", "Chethan refused the real proposal; the gate refused with 0 network requests",
        f"state/approvals/{RUN}.jsonl; state/decisions/{RUN}.jsonl",
        f"{appr_real[-1]['decision']} by {appr_real[-1]['approver']!r} at {appr_real[-1]['approved_at']}; gate "
        f"{dec_real[-1]['decision']}, network {dec_real[-1]['budget']['network']}",
        appr_real[-1]["decision"] == "refuse" and dec_real[-1]["decision"] == "refuse" and dec_real[-1]["budget"]["network"] == "0/200")
    add("D2", "Chethan approved the recovery; the gate re-checked both postings live and acted (2 requests)",
        f"state/approvals/{REC}.jsonl; state/decisions/{REC}.jsonl; state/approved/{REC}.json",
        f"{appr_rec[-1]['decision']} at {appr_rec[-1]['approved_at']} (simulated {appr_rec[-1]['simulated']}); gate on "
        f"{dec12['decided_at']}: {dec12['decision']}, re-checks {[p['recheck']['result'] for p in dec12['postings']]}, "
        f"re-check verdicts {[p['recheck'].get('verdict') for p in dec12['postings']]}, network {dec12['budget']['network']}; "
        f"approved file {(HERE / f'state/approved/{REC}.json').exists()}",
        appr_rec[-1]["decision"] == "approve" and not appr_rec[-1]["simulated"] and dec12["decision"] == "act"
        and [p["recheck"]["result"] for p in dec12["postings"]] == ["live", "live"],
        note="True of what the Dec 12 gate did, but that act was wrong: both postings were filter-rejected and the "
             "gate should have refused (review finding 1, FRICTIONAL 12; fixed Dec 14, see X1 to X3).")
    add("D3", "Chethan typed the commands; Claude Code executed them", "FRICTIONAL.md entry 1 (Chethan's statement)",
        "stated in FRICTIONAL.md; the records cannot show who pressed enter", True, "QUALIFIED",
        "Supported by Chethan's own statement, not by a machine record.")

    # ---- build
    add("B1", "The changed-posting demo acted, then refused the old approval (fingerprint mismatch)", "demos/changed-posting/result.json",
        f"before {demo['before']['decision']}, after {demo['after']['decision']}: {demo['after']['reasons'][0][:40]}…",
        demo["before"]["decision"] == "act" and demo["after"]["decision"] == "refuse")
    add("B2", "JS4's agent/ and config/ were copied unchanged (sha256 identical)", "recomputed now: sha256 of each file in both folders",
        f"{len(same)} of {len(copied)} identical", len(same) == len(copied))
    add("B3", "130 tests pass", b3_rec.name,
        f"{b3_line} ({b3_rec.read_text().splitlines()[0]})",
        b3_line.startswith("130 passed"),
        note="The Dec 12 claim had no saved output; this record was made on re-running.")
    mut_rec = sorted((HERE / "evidence").glob("mutations-*.json"))
    mut = json.loads(mut_rec[-1].read_text()) if mut_rec else None
    names = ["expiry 25h", "attention 11", "no newer-run expiry", "no gone refusal", "SIMULATED allowed on REAL"]
    add("B4", "5 deliberate mutations of the gate were each caught by at least one test",
        f"{mut_rec[-1].name} (from evidence/mutation_check.py)" if mut_rec else "none",
        (f"ran {mut['ran_at']}; baseline {mut['baseline']['summary']}; caught {mut['caught']}: "
         + "; ".join(f"{m['mutation']} -> {len(m['failing_tests'])} failed" for m in mut["mutations"])) if mut else "no record",
        bool(mut) and mut["baseline"]["exit"] == 0 and [m["mutation"] for m in mut["mutations"]] == names
        and all(m["caught"] for m in mut["mutations"]),
        note="The Dec 12 run (named in commit 55d092d) saved no output; this record was made by re-running the same 5 "
             "mutations on Dec 14, on the gate as it is after the finding-1 fix, with a stored script.")
    conf_rec = sorted((HERE / "evidence").glob("conformance-*.txt"))
    conf = conf_rec[-1].read_text() if conf_rec else ""
    m_n = re.search(r"conformance: (\d+) files", conf)
    conf_ok = bool(m_n) and "all conform" in conf and conf.strip().endswith("exit 0")
    add("B5", "The conformance check passed on 65 files", conf_rec[-1].name if conf_rec else "none",
        f"{conf.splitlines()[0][4:24] if conf else 'no record'}: {m_n.group(1) if m_n else '?'} files, "
        f"{'all conform' if conf_ok else 'not all conform'}", conf_ok,
        "QUALIFIED" if conf_ok and m_n.group(1) != "65" else None,
        f"Narrower: the Dec 12 run on 65 files saved no output. Re-run on Dec 14 on the whole folder: all "
        f"{m_n.group(1) if m_n else '?'} files conform. The folder has grown since Dec 12, so this is not the same set of files.")

    # ---- Dec 14: after the review
    add("X1", "After the finding-1 fix, 132 tests pass", test_rec[-1].name if test_rec else "none",
        f"{test_line} ({test_rec[-1].read_text().splitlines()[0] if test_rec else 'no record'})",
        bool(test_line and test_line.startswith("132 passed")),
        note="The two new tests' failures before the fix are recorded only in commit cdc5102's message, not in a saved output.")
    add("X2", "gate.check on the recovery on Dec 14 refused because Chethan's approval had expired (0 network)",
        f"state/decisions/{REC}.jsonl (Dec 14 line)",
        f"{[(d['decided_at'], d['decision'], d['budget']['network'], d['reasons'][0][:30]) for d in dec14]}",
        len(dec14) == 1 and dec14[0]["decision"] == "refuse" and dec14[0]["reasons"][0].startswith("expired")
        and dec14[0]["budget"]["network"] == "0/200",
        note="Expiry refused it before any re-check, so this decision does not test the fix; X3 does.")
    add("X3", "A labeled REPLAY of the Dec 12 decision with the fixed gate refused both postings as filter-rejected (2 network)",
        "controlled-failure/REPLAY-after-fix.json",
        f"label starts {replay['label'][:7]!r}; clock {replay['clock_set_to']}; original {replay['original_decision']}; "
        f"replay {replay['replay_decision']}; {[x['decision'] for x in replay['postings']]}; network {replay['budget']['network']}",
        replay["label"].startswith("REPLAY") and replay["original_decision"] == "act" and replay["replay_decision"] == "refuse"
        and all(x["decision"] == "refuse" and any("filter verdict is rejected" in r for r in x["reasons"]) for x in replay["postings"])
        and len(replay["postings"]) == 2 and replay["budget"]["network"] == "2/200",
        note="A replay, not a gate decision: nothing was written to state/.")
    add("X4", "The JS5 run-log entries were moved out of logs/RUN_LOG.md, which is back to its state before 9958368",
        "git diff 9958368^ -- logs/RUN_LOG.md; logs/runs/fall-2026-chethangowda-git-1.md",
        f"RUN_LOG.md diff empty: {runlog_same}; Dec 12 entries in the new file: {moved.count('### 2026-12-12 — INFO 7375 JS5 gate')}",
        runlog_same and moved.count("### 2026-12-12 — INFO 7375 JS5 gate") == 2)

    removed = [{"claim": "The real shortlisted posting reads like a PERM labor-certification ad",
                "why": "Claude Code's own reading, not a record and not a check. No file supports it, so it is taken out of "
                       "the report. The facts it rested on (Master's or foreign equivalent, 2 years in the position offered, "
                       "an exact salary, 'submit resume … with job title in subject line') are in the saved posting; the "
                       "conclusion is not.", "was_in": "step-6 report to Chethan, Dec 12"}]
    return C, removed


def render(C, removed):
    count = {s: sum(c["status"] == s for c in C) for s in ("SUPPORTED", "QUALIFIED", "UNSUPPORTED", "MISMATCH")}
    L = ["# Claim-to-evidence graph", "", "## Executive summary", "",
         "This page checks every claim in Job-Search Agent 5's final report against the file that should prove it. "
         "A script re-reads each file and recomputes the number or fact, so a claim stands only if a record produces it. "
         "Read it before repeating any number from the report.", "",
         f"- **{count['SUPPORTED']} claims are supported** by a record that gives the same value.",
         f"- **{count['QUALIFIED']} are supported only in a narrower form** (the narrower wording is given).",
         f"- **{count['UNSUPPORTED']} have no record** and are marked UNSUPPORTED.",
         f"- {count['MISMATCH']} claims disagree with their record.",
         f"- **{len(removed)} orphan claim was removed** from the report (shown struck through below).", "",
         "## Run record", "", "| | |", "|---|---|", "| Command | `python3 evidence/check_claims.py` (no network) |",
         "| Claims from | Claude Code's step-6 report to Chethan (Dec 12) and the Dec 12 run-log entries (now in logs/runs/fall-2026-chethangowda-git-1.md); X1 to X4: the Dec 14 fixes after the review |",
         "| Machine output | `evidence/claims-check.json` |", "",
         "## Graph", "", "Each row: claim → record (file and field) → value recomputed from that record → status.", "",
         "| Id | Claim | Record | Recomputed from the record | Status |", "|---|---|---|---|---|"]
    for c in C:
        cell = c["recomputed"].replace("|", "/")
        L.append(f"| {c['id']} | {c['claim']} | `{c['record']}` | {cell} | **{c['status']}** |")
    L += ["", "## Notes on QUALIFIED and UNSUPPORTED claims", ""]
    L += [f"- **{c['id']} ({c['status']}):** {c['note']}" for c in C if c["status"] in ("QUALIFIED", "UNSUPPORTED")]
    L += ["", "## Orphan claim removed", ""]
    for r in removed:
        L += [f"- ~~{r['claim']}~~ (was in: {r['was_in']})", f"  - Why removed: {r['why']}"]
    L += ["", "## How the claims connect", "", "```",
          "skip rate 7/7 (E1) ─ evaluation/results.json ─ gate/evaluate.py ─ APPROVAL.md §5",
          "real proposal (R5) ─ state/proposals/<run>.json ─ runs/<run>/trace.jsonl + checks.jsonl ─ gate/run.py ─ APPROVAL.md §1,3",
          "  └ 'shortlisted job is live' (R8, QUALIFIED) ─ runs/<run>/liveness.jsonl (09:36Z only)",
          "controlled failure (F1) ─ controlled-failure/result.json ─ gate/check.py live_recheck ─ PREDICTION.md (F2)",
          "  └ recovery (F5) ─ state/proposals/SYNTHETIC-recovery-… ─ approved by Chethan (D2) ─ state/approved/",
          "budget (E5, R3, F4) ─ each record's budget field ─ agent/budget.py (JS4 limits 200 / 50 / 600 s)",
          "```", ""]
    return "\n".join(L)


def main():
    C, removed = claims()
    out = HERE / "evidence"
    (out / "claims-check.json").write_text(json.dumps({"claims": C, "removed": removed}, indent=2, ensure_ascii=False) + "\n")
    (out / "CLAIMS.md").write_text(render(C, removed), encoding="utf-8")
    for c in C:
        print(f"{c['id']:3} {c['status']:11} {c['claim'][:70]}")
    return 1 if any(c["status"] == "MISMATCH" for c in C) else 0


if __name__ == "__main__":
    sys.exit(main())
