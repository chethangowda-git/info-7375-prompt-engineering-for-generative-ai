"""`python3 -m agent.run [--premortem-trigger] [--label LABEL]`: one real run, PLAN.md v1.1.

Steps (PLAN.md section 1, with the v1.1 changes):
  1 load memory (creates version 0 on the first run)
  2 fetch: watcher A (Greenhouse: atlassp, hubspotjobs) and watcher B (Lever: analyticpartners),
    side by side, one attempt per board, no retries
  3 filter (JS3 filter.py v1.4) and score (JS3 scorer: one `claude -p` per filter-relevant posting)
    -> trace.jsonl and summary.json are written HERE, before step 4
  4 verify: liveness of every current AND remembered posting through the board API, plus the
    location / work-authorization / pay / new checks, two control probes, and the summary recount
  5 save memory, once per watcher, same file, versioned (re-read before saving, merge once)
  6 report
Every handoff (PLAN.md section 3, v1.1) is checked in code and written to run.json "edges".
"""

import argparse
import json
import subprocess
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from . import boards as B
from . import budget as BG
from . import checks as K
from . import claims as C
from . import diff as D
from . import fetch, js3, liveness, memory, policy, records, report

ROOT = Path(policy.ROOT)
STATE = ROOT / "state"
TIMEOUT_S = 30
POLITE_DELAY_S = 0.2                      # hand-set pause between per-posting API calls
WATCHERS = {"A": ["atlassp", "hubspotjobs"], "B": ["analyticpartners"]}
CONTROL_IDS = {"greenhouse": ("hubspotjobs", "1"), "lever": ("analyticpartners", "00000000-0000-0000-0000-000000000000")}
VERDICTS = {"relevant", "rejected", "cannot_tell"}
RESULTS = {"pass", "fail", "cannot_tell"}

flt = js3.filter_module()


def utc(dt=None):
    return (dt or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")


def jdump(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


class Run:
    def __init__(self, label, premortem, fetcher=fetch.http_fetch, state_dir=STATE):
        self.started = datetime.now(timezone.utc)
        self.run_id = self.started.strftime("%Y%m%dT%H%M%SZ")
        self.label, self.premortem, self.fetcher, self.state = label, premortem, fetcher, Path(state_dir)
        n = 1
        while (ROOT / "runs" / self.run_id).exists():      # two runs in the same second never share a folder
            n += 1
            self.run_id = f"{self.started.strftime('%Y%m%dT%H%M%SZ')}-{n}"
        self.dir = ROOT / "runs" / self.run_id
        self.dir.mkdir(parents=True, exist_ok=False)
        self.budget = BG.Budget()
        self.cfg = {b["name"]: b for b in json.loads((ROOT / "config" / "boards.json").read_text())}
        self.edges, self.flags, self.watcher_errors = [], [], {}
        self.boards, self.postings, self.trace, self.check_rows, self.live_log = {}, {}, [], [], []
        self.lock = threading.Lock()
        self.stopped = None

    # -------------------------------------------------------------- helpers
    def edge(self, name, condition, ok, detail):
        self.edges.append({"edge": name, "condition": condition, "result": "pass" if ok else "fail", "detail": detail})
        return ok

    def get(self, url):
        """One counted GET. Raises BudgetExceeded before the request if the budget is spent."""
        self.budget.spend("network")
        try:
            code, body = self.fetcher(url, timeout=TIMEOUT_S)
            return {"fetched_at": utc(), "status_code": code, "body": body}
        except Exception as e:                       # PermissionError, TimeoutError, OSError, ValueError
            return {"fetched_at": utc(), "error": f"{type(e).__name__}: {e}"}

    # -------------------------------------------------------------- step 1
    def step1(self):
        self.mem, self.N = memory.load(self.state, writer=f"run {self.run_id}")
        self.edge("1->2", "memory parses and has an integer version N", isinstance(self.N, int),
                  f"version {self.N}, {len(self.mem['postings'])} remembered postings")

    # -------------------------------------------------------------- step 2 (per watcher)
    def fetch_watcher(self, w):
        for name in WATCHERS[w]:
            b = self.cfg[name]
            try:
                attempt = self.get(b["url"])
            except BG.BudgetExceeded as e:
                attempt = {"fetched_at": utc(), "error": str(e)}
            raw = ROOT / "jobs" / "raw" / f"{name}-{self.run_id}.json"
            policy.check_write(raw)
            raw.parent.mkdir(parents=True, exist_ok=True)
            with open(raw, "x", encoding="utf-8") as f:
                json.dump({"board": name, "url": b["url"], "run_at": utc(self.started), "attempts": [attempt]},
                          f, indent=2, ensure_ascii=False)
                f.write("\n")
            st = B.board_status(b["ats"], attempt)
            problems = B.posting_problems(b["ats"], st["jobs"]) if st["jobs"] else []
            with self.lock:
                self.boards[name] = {"watcher": w, "platform": b["ats"], "list_url": b["url"],
                                     "fetched_at": attempt["fetched_at"], "raw_file": str(raw.relative_to(ROOT)),
                                     "status": st["status"], "reason": st["reason"], "count": st["count"],
                                     "total": st["total"], "problems": problems, "jobs": st["jobs"]}

    # -------------------------------------------------------------- step 3 (per watcher)
    def filter_watcher(self, w):
        rows = []
        for name in WATCHERS[w]:
            b = self.boards.get(name)
            if not b or not b["jobs"]:
                continue
            for job in b["jobs"]:
                p = flt.normalize(job, b["platform"], name)
                fres = flt.evaluate(p)
                fres["filter_version"] = flt.FILTER_VERSION
                key = memory.record_key(b["platform"], name, p["id"])
                cl = [C.live_claim(b["list_url"], b["fetched_at"]), C.new_claim(key, self.mem),
                      C.location_claim(fres, p["location"]), C.sponsorship_claim(fres, p["description"] or ""),
                      C.pay_claim(b["platform"], job, p["description"] or "")]
                rows.append({"key": key, "board": name, "platform": b["platform"], "id": p["id"],
                             "title": p["title"], "location": p["location"], "verdict": fres["verdict"],
                             "failed_checks": fres["failed_checks"], "cannot_tell_reasons": fres["cannot_tell"],
                             "new": cl[1]["value"], "claims": cl, "score": None, "_job": job, "_p": p, "_fres": fres})
        for r in rows:
            if r["verdict"] == "relevant":
                r["score"] = self.score(r)
        with self.lock:
            self.trace += rows

    def score(self, row):
        """JS3 scorer, configuration B0 (prompt P1, posting text only): one `claude -p` call."""
        try:
            self.budget.spend("claude")
        except BG.BudgetExceeded as e:
            return {"ok": False, "error": str(e)}
        sc = js3.score_module()
        prompt = sc.PROMPTS["P1"].format(context=sc.context_text("posting", row["_p"], None))
        ans = sc.ask_claude(prompt)
        return {"config": "B0", "model": sc.MODEL, "label": "model judgment", **{k: ans.get(k) for k in ("ok", "fit", "reason", "error")}}

    # -------------------------------------------------------------- step 4 (per watcher)
    def check_live(self, platform, board, pid):
        url = liveness.api_url(platform, board, pid)
        if self.budget.out_of_time():
            res = {"result": "cannot_tell", "reason": "time budget spent: not checked", "http_status": None}
            at = utc()
        else:
            try:
                a = self.get(url)
                time.sleep(POLITE_DELAY_S)
                res = liveness.classify(platform, pid, status=a.get("status_code"), body=a.get("body"), error=a.get("error"))
                at = a["fetched_at"]
            except BG.BudgetExceeded as e:
                res, at = {"result": "cannot_tell", "reason": f"{e}: not checked", "http_status": None}, utc()
        with self.lock:
            self.live_log.append({"board": board, "id": pid, "url": url, "checked_at": at, **res})
        return res, url, at

    def verify_watcher(self, w):
        out, statuses = [], {}
        mine = [r for r in self.trace if r["board"] in WATCHERS[w]]
        for r in mine:
            b, job, text = self.boards[r["board"]], r["_job"], self.stored_text(r)
            res, url, at = self.check_live(r["platform"], r["board"], r["id"])
            statuses[r["key"]] = (res, url, at)
            prev_coll = (self.mem["boards"].get(r["board"]) or {}).get("last_collected_at")
            by = {c["claim"]: c for c in r["claims"]}
            results = {
                "live": {"result": {"live": "pass", "gone": "fail"}.get(res["result"], "cannot_tell"),
                         "reason": res["reason"], "evidence": f"GET {url} -> {res['http_status']}"},
                "new": K.check_new(by["new"], r["platform"], job, prev_coll),
                "location": K.check_location(by["location"], r["platform"], job),
                "work_authorization": K.check_sponsorship(by["work_authorization"], text),
                "pay": K.check_pay(by["pay"], r["platform"], job, text)}
            for name, chk in results.items():
                out.append({"key": r["key"], "board": r["board"], "title": r["title"], "claim": name,
                            "claim_value": by[name]["value"], **chk})
        listed = {r["key"] for r in mine}
        remembered = [rec for k, rec in self.mem["postings"].items() if rec["board"] in WATCHERS[w] and k not in listed]
        for rec in remembered:
            res, url, at = self.check_live(rec["platform"], rec["board"], rec["id"])
            statuses[rec["key"]] = (res, url, at)
            was = (rec["facts"].get("status") or {}).get("value")
            out.append({"key": rec["key"], "board": rec["board"], "title": rec["facts"]["title"]["value"],
                        "claim": "remembered_live", "claim_value": was,
                        "result": {"live": "pass", "gone": "fail"}.get(res["result"], "cannot_tell"),
                        "reason": res["reason"], "evidence": f"GET {url} -> {res['http_status']}; memory said {was}"})
        with self.lock:
            self.check_rows += out
            self.statuses = {**getattr(self, "statuses", {}), **statuses}

    def stored_text(self, row):
        """Re-read the posting text from the raw file ON DISK, not from the in-memory row (#18)."""
        raw = json.loads((ROOT / self.boards[row["board"]]["raw_file"]).read_text(encoding="utf-8"))
        jobs = B.jobs_from_body(row["platform"], raw["attempts"][-1].get("body")) or []
        job = next((j for j in jobs if str(j.get("id")) == row["id"]), None)
        return (flt.normalize(job, row["platform"], row["board"])["description"] or "") if job else ""

    def controls(self):
        """Deliberate break: ids that do not exist must come back gone (tests the 404 rule on the real APIs)."""
        rows = []
        for platform, (board, pid) in CONTROL_IDS.items():
            res, url, at = self.check_live(platform, board, pid)
            rows.append({"platform": platform, "url": url, "checked_at": at, "expected": "gone", **res,
                         "outcome": "as expected" if res["result"] == "gone" else "NOT as expected"})
        return rows

    # -------------------------------------------------------------- step 5 (per watcher)
    def delta(self, w):
        postings, bstate = {}, {}
        for name in WATCHERS[w]:
            b = self.boards.get(name)
            prev_b = self.mem["boards"].get(name) or {}
            bstate[name] = {"watcher": w, "platform": self.cfg[name]["ats"], "list_url": self.cfg[name]["url"],
                            "last_status": b["status"] if b else "not_collected",
                            "last_attempt_at": b["fetched_at"] if b else None,
                            "last_count": b["count"] if b else None, "last_total": b["total"] if b else None,
                            "last_raw_file": b["raw_file"] if b else None,
                            "last_collected_at": (b["fetched_at"] if b and b["status"] == "collected"
                                                  else prev_b.get("last_collected_at"))}
        for r in self.trace:
            if r["board"] not in WATCHERS[w]:
                continue
            b = self.boards[r["board"]]
            rec = records.build(platform=r["platform"], board=r["board"], posting=r["_p"], fres=r["_fres"],
                                list_url=b["list_url"], fetched_at=b["fetched_at"], run_id=self.run_id,
                                prev=self.mem["postings"].get(r["key"]))
            res, url, at = self.statuses[r["key"]]
            postings[r["key"]] = records.set_status(rec, res, api_url=url, checked_at=at, run_id=self.run_id)
        for k, rec in self.mem["postings"].items():
            if rec["board"] in WATCHERS[w] and k not in postings:
                b = self.boards.get(rec["board"]) or {}
                rec = records.mark_not_listed(json.loads(json.dumps(rec)), board_status=b.get("status", "not_collected"),
                                              list_url=self.cfg[rec["board"]]["url"], fetched_at=b.get("fetched_at") or utc(),
                                              run_id=self.run_id)
                if k in self.statuses:
                    res, url, at = self.statuses[k]
                    rec = records.set_status(rec, res, api_url=url, checked_at=at, run_id=self.run_id)
                postings[k] = rec
        return {"boards": bstate, "postings": postings}

    def save_all(self):
        barrier, a_done = threading.Barrier(2), threading.Event()
        results = {}

        def save(w):
            d = self.delta(w)
            missing = {k: records.missing_provenance(v) for k, v in d["postings"].items()}
            missing = {k: v for k, v in missing.items() if v}
            with self.lock:
                self.provenance_missing = {**getattr(self, "provenance_missing", {}), **missing}
            hook = None
            if self.premortem:
                hook = (lambda: barrier.wait(timeout=60)) if w == "A" else (lambda: (barrier.wait(timeout=60), a_done.wait(timeout=60)))
            try:
                results[w] = memory.save_with_merge(self.state, self.mem, self.N, d, writer=f"run {self.run_id} watcher {w}",
                                                    before_save=hook)
            except memory.StaleWrite as e:
                results[w] = {"refused": str(e)}
            finally:
                if w == "A":
                    a_done.set()

        with ThreadPoolExecutor(max_workers=2) as ex:
            list(ex.map(self.isolated(save), WATCHERS))
        return results

    def isolated(self, fn):
        """One watcher crashing must not stop the other (#28)."""
        def run(w):
            try:
                fn(w)
            except Exception as e:
                self.watcher_errors.setdefault(w, []).append(f"{fn.__name__}: {type(e).__name__}: {e}")
                traceback.print_exc()
        return run

    # -------------------------------------------------------------- the run
    def run(self):
        self.step1()
        with ThreadPoolExecutor(max_workers=2) as ex:
            list(ex.map(self.isolated(self.fetch_watcher), WATCHERS))
        problems = {n: b["problems"] for n, b in self.boards.items() if b["problems"]}
        ok = self.edge("2->3", "each board has a posting list (every posting with id, title, URL; ids unique) or a "
                       "not-collected / not-confirmed marker", len(self.boards) == len(self.cfg) and not problems,
                       {n: f"{b['status']} ({b['count']} postings, total {b['total']})" for n, b in self.boards.items()}
                       | ({"problems": problems} if problems else {}))
        usable = [n for n, b in self.boards.items() if b["status"] in ("collected", "partial")]
        if not usable:
            self.stopped = "no board returned postings (both watchers failed or were empty): stopped before step 3, memory not saved"
            return self.finish(saved=None)
        if not ok:
            self.stopped = "edge 2->3 failed: stopped before step 3, memory not saved"
            return self.finish(saved=None)

        with ThreadPoolExecutor(max_workers=2) as ex:
            list(ex.map(self.isolated(self.filter_watcher), WATCHERS))
        ids_in = {(n, str(j.get("id"))) for n in usable for j in self.boards[n]["jobs"]}
        ids_out = [(r["board"], r["id"]) for r in self.trace]
        ok = self.edge("3->4", "set of (board, id) in == set out, no duplicates, every verdict in "
                       "{relevant, rejected, cannot_tell} with its failed checks",
                       ids_in == set(ids_out) and len(ids_out) == len(set(ids_out))
                       and all(r["verdict"] in VERDICTS and isinstance(r["failed_checks"], list) for r in self.trace),
                       f"in {len(ids_in)}, out {len(ids_out)}, unique out {len(set(ids_out))}")
        self.write_trace_and_summary()                   # v1.1: written BEFORE step 4 checks it
        if not ok:
            self.stopped = "edge 3->4 failed: stopped before step 4, memory not saved"
            return self.finish(saved=None)

        with ThreadPoolExecutor(max_workers=2) as ex:
            list(ex.map(self.isolated(self.verify_watcher), WATCHERS))
        self.control_rows = self.controls()
        self.summary_check = K.check_summary(json.loads((self.dir / "summary.json").read_text()),
                                             [json.loads(l) for l in (self.dir / "trace.jsonl").read_text().splitlines()])
        for f in self.summary_check:
            if f["result"] == "fail":
                self.flags.append(f"summary claim dropped: {f['field']} claimed {f['claimed']}, trace has {f['recount']}")
        expected_claims = {(r["key"], c["claim"]) for r in self.trace for c in r["claims"]}
        got = {(c["key"], c["claim"]) for c in self.check_rows if c["claim"] != "remembered_live"}
        bad = [c for c in self.check_rows if c["result"] not in RESULTS or not c.get("reason")]
        ok = self.edge("4->5", "every claim has a check result (pass / fail / cannot_tell) with a reason and a quote "
                       "or HTTP status; the summary's numbers equal a recount of the trace file",
                       expected_claims == got and not bad,
                       f"{len(expected_claims)} claims, {len(got)} checked, {len(bad)} malformed; summary recount: "
                       + ("all equal" if all(f["result"] == "pass" for f in self.summary_check) else "MISMATCH (claim dropped)"))
        if not ok:
            self.stopped = "edge 4->5 failed: memory not saved"
            return self.finish(saved=None)

        saved = self.save_all()
        mine = [e for e in memory.read_log(self.state) if str(e.get("writer", "")).startswith(f"run {self.run_id}")]
        accepted = [e for e in mine if e["attempt"] == "save" and e["result"] == "accepted"]
        final_v = memory.current_version(self.state)
        self.edge("5->6", "every accepted write had expected == found; final version == N + accepted writes; "
                  "every remembered fact has board, URL and fetch time",
                  all(e["expected"] == e["found"] for e in accepted) and final_v == self.N + len(accepted)
                  and not getattr(self, "provenance_missing", {}),
                  f"N={self.N}, accepted writes {len(accepted)}, final version {final_v}, "
                  f"records missing provenance: {len(getattr(self, 'provenance_missing', {}))}")
        return self.finish(saved=saved)

    def write_trace_and_summary(self):
        counters = {"postings": 0, "relevant": 0, "rejected": 0, "cannot_tell": 0, "new": 0, "by_board": {}}
        with open(self.dir / "trace.jsonl", "w", encoding="utf-8") as f:
            for r in self.trace:
                counters["postings"] += 1
                counters[r["verdict"]] += 1
                counters["new"] += 1 if r["new"] else 0
                counters["by_board"][r["board"]] = counters["by_board"].get(r["board"], 0) + 1
                f.write(json.dumps({k: v for k, v in r.items() if not k.startswith("_")}, ensure_ascii=False) + "\n")
        jdump(self.dir / "summary.json", counters)

    def finish(self, saved):
        final_v = memory.current_version(self.state)
        with open(self.dir / "checks.jsonl", "w", encoding="utf-8") as f:
            for c in self.check_rows:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")
        with open(self.dir / "liveness.jsonl", "w", encoding="utf-8") as f:
            for c in self.live_log:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")
        diff_md = None
        if saved is not None and final_v != self.N:
            old = json.loads((self.state / "versions" / f"v{self.N:04d}.json").read_text())
            new = json.loads((self.state / "versions" / f"v{final_v:04d}.json").read_text())
            diff_md = D.markdown(D.diff(old, new), f"v{self.N:04d}", f"v{final_v:04d}")
            (self.dir / "diff.md").write_text(diff_md, encoding="utf-8")
        rec = {"run_id": self.run_id, "label": self.label, "started_at": utc(self.started), "finished_at": utc(),
               "premortem_trigger": self.premortem, "stopped": self.stopped,
               "memory": {"read_version": self.N, "final_version": final_v, "saves": saved,
                          "write_log_this_run": [e for e in memory.read_log(self.state)
                                                 if str(e.get("writer", "")).startswith(f"run {self.run_id}")]},
               "boards": {n: {k: v for k, v in b.items() if k != "jobs"} for n, b in self.boards.items()},
               "budget": self.budget.report(), "edges": self.edges, "flags": self.flags,
               "watcher_errors": self.watcher_errors, "controls": getattr(self, "control_rows", []),
               "summary_check": getattr(self, "summary_check", []), "js3": js3.provenance(),
               "tool_versions": {"python": sys.version.split()[0]}}
        jdump(self.dir / "run.json", rec)
        md = report.render(rec, self.trace, self.check_rows, self.mem, diff_md)
        (self.dir / "report.md").write_text(md, encoding="utf-8")
        ok, detail = report.self_check(md, self.dir)
        rec["edges"].append({"edge": "6->done", "condition": "report numbers equal a recount of trace.jsonl; every "
                             "dropped claim and failed check appears under Flagged", "result": "pass" if ok else "fail",
                             "detail": detail})
        jdump(self.dir / "run.json", rec)
        (self.dir / "report.md").write_text(report.render(rec, self.trace, self.check_rows, self.mem, diff_md), encoding="utf-8")
        return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--label", default="real run")
    ap.add_argument("--premortem-trigger", action="store_true",
                    help="force both watchers to read the same version before either saves (PLAN.md section 9)")
    a = ap.parse_args(argv)
    rec = Run(a.label, a.premortem_trigger).run()
    print(json.dumps({"run_id": rec["run_id"], "stopped": rec["stopped"], "budget": rec["budget"],
                      "memory": {k: rec["memory"][k] for k in ("read_version", "final_version", "saves")},
                      "edges": [(e["edge"], e["result"]) for e in rec["edges"]], "flags": rec["flags"]}, indent=2))
    return 0 if not rec["stopped"] and all(e["result"] == "pass" for e in rec["edges"]) else 1


if __name__ == "__main__":
    sys.exit(main())
