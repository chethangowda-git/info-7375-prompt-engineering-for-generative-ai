"""JS3 scorer: the Reallocation Engine's Bayesian Role Scorer (inherited, unchanged)
fed by one Claude prompt for `fit`. Measured on the heldout labels only.

  python3 score/score.py run <CONFIG>     # score the heldout postings with one configuration
  python3 score/score.py metrics          # recompute metrics.json from every finished run

The scorer itself is ../../../../scripts/score/role-scorer.mjs (book Ch.11), run
unchanged through its CLI:
    composite = (sponsorship.p * 0.35 + fit.p * 0.30) * liveness * timeline
    Apply >= 0.30 (Consider if a soft spot), Consider >= 0.20, else Skip; a gate <= 0.05 -> Skip.
JS3 computes the inputs:
    sponsorship.p  from filter.label_claim("sponsors visas") on the posting text (SPONSOR_P)
    fit.p          from one `claude -p` call (PROMPTS), run from a neutral folder outside
                   the repo, no tools, no MCP servers, no user/project settings, no session saved
    liveness       1.0: the posting was live on the board when collected (2026-11-26)
    timeline       1.0: the persona states no start-date constraint
Prediction: a posting is predicted "relevant" if its final recommendation is in RELEVANT_IF.

Every configuration below was fixed and committed BEFORE any run, so no change was
chosen after seeing heldout results. Each change differs from the previous
configuration in exactly one thing.
"""

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
JS3 = HERE.parent
REPO = JS3.parents[2]
sys.path.insert(0, str(JS3))
import filter as flt  # noqa: E402

ROLE_SCORER = REPO / "scripts" / "score" / "role-scorer.mjs"
NEUTRAL = Path(tempfile.gettempdir()) / "js3-neutral"
MODEL = "claude-sonnet-5-5"          # hand-set
DESCRIPTION_CHARS = 6000             # hand-set: description characters given to Claude
CLAUDE_TIMEOUT_S = 300               # hand-set
SPONSOR_P = {"supported": (1.0, "stated"), "insufficient": (0.5, "unknown"), "contradicted": (0.0, "none")}  # hand-set
LIVENESS = 1.0                       # hand-set (record: posting present at collection)
TIMELINE = 1.0                       # hand-set (persona gives no start-date constraint)
FIT_CAP = 0.2                        # hand-set, used only in prompt P2

PERSONA = ("Job seeker (fictional persona): Arjun Mehta. About 3 years of experience as a "
           "frontend-focused software engineer (Angular, TypeScript). On F-1 OPT: can only work "
           "in the United States, needs visa sponsorship, and needs an E-Verify employer.")

PROMPTS = {
    "P1": ("You are scoring how well one job posting fits a job seeker. Reply only with the JSON "
           "the schema asks for.\n\n" + PERSONA + "\n\n"
           "fit: a number from 0 to 1, how well this job fits Arjun's experience and goals.\n"
           "reason: one sentence.\n\n{context}"),
    "P2": ("You are scoring how well one job posting fits a job seeker. Reply only with the JSON "
           "the schema asks for.\n\n" + PERSONA + "\n\n"
           "fit: a number from 0 to 1, how well this job fits Arjun's experience and goals.\n"
           "reason: one sentence.\n\n"
           "Rules:\n"
           "- Judge only from the posting text below. A keyword alone is not evidence: the word "
           "\"rest\" in a benefits sentence is not REST APIs.\n"
           f"- If the role is not software engineering (frontend, full-stack, or backend), fit must be at most {FIT_CAP}.\n"
           f"- If the job is outside the United States, fit must be at most {FIT_CAP}.\n"
           "- If the posting does not say something, treat it as unknown; do not assume it.\n\n"
           "{context}"),
}

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["fit", "reason"],
          "properties": {"fit": {"type": "number", "minimum": 0, "maximum": 1},
                         "reason": {"type": "string"}}}

# Baseline, a repeat of the baseline (to see run-to-run noise), then one change at a time.
CONFIGS = {
    "B0":        {"prompt": "P1", "context": "posting",        "filter_gate": False, "relevant_if": ["Apply", "Consider"],
                  "change": "baseline"},
    "B0-repeat": {"prompt": "P1", "context": "posting",        "filter_gate": False, "relevant_if": ["Apply", "Consider"],
                  "change": "none: same as B0, re-run to measure run-to-run noise"},
    "C1":        {"prompt": "P2", "context": "posting",        "filter_gate": False, "relevant_if": ["Apply", "Consider"],
                  "change": "prompt: P1 -> P2 (evidence rules and fit caps)"},
    "C2":        {"prompt": "P2", "context": "posting+filter", "filter_gate": False, "relevant_if": ["Apply", "Consider"],
                  "change": "context: also give Claude the filter's verdict, failed checks, and matched words"},
    "C3":        {"prompt": "P2", "context": "posting+filter", "filter_gate": False, "relevant_if": ["Apply"],
                  "fits_from": "C2", "change": "setting: predict relevant only for Apply (was Apply or Consider)"},
    "C4":        {"prompt": "P2", "context": "posting+filter", "filter_gate": True,  "relevant_if": ["Apply"],
                  "fits_from": "C2", "change": "filter file: FILTER.md v1.3 as a hard gate (filter-rejected -> Skip)"},
}


# ------------------------------------------------------------------ data
def heldout_rows():
    rows = list(csv.DictReader(open(JS3 / "labels" / "label_sheet.csv", encoding="utf-8")))
    return [r for r in rows if r["split"] == "heldout"]


def postings_by_id():
    out = {}
    for board, platform in flt.BOARDS.items():
        jobs, err = flt.load_board(flt.latest_raw(JS3 / "jobs" / "raw", board), board)
        for j in jobs or []:
            p = flt.normalize(j, platform, board)
            out[p["id"]] = p
    return out


def filter_results():
    return {p["id"]: p for p in json.load(open(JS3 / "results.json", encoding="utf-8"))["postings"]}


def context_text(kind, posting, fres):
    desc = (posting["description"] or "")[:DESCRIPTION_CHARS]
    text = f"Title: {posting['title']}\nLocation: {posting['location']}\nDescription:\n{desc}"
    if kind == "posting+filter":
        names = {c["check"]: c["name"] for c in fres["checks"]}
        failed = ", ".join(f"{n} {names[n]}" for n in fres["failed_checks"]) or "none"
        matched = "; ".join(f"check {c['check']}: {', '.join(c['matched'])}" for c in fres["checks"] if c["matched"]) or "none"
        text += (f"\n\nRule-based filter result (FILTER.md {flt.FILTER_VERSION}): verdict {fres['verdict']}; "
                 f"failed checks: {failed}; matched words: {matched}.")
    return text


# ------------------------------------------------------------------ Claude
def ask_claude(prompt):
    NEUTRAL.mkdir(parents=True, exist_ok=True)
    cmd = ["claude", "-p", "--model", MODEL, "--output-format", "json", "--json-schema", json.dumps(SCHEMA),
           "--tools", "", "--strict-mcp-config", "--setting-sources", "project",
           "--disable-slash-commands", "--no-session-persistence"]
    t0 = time.time()
    proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=NEUTRAL, timeout=CLAUDE_TIMEOUT_S)
    elapsed = round(time.time() - t0, 2)
    try:
        out = json.loads(proc.stdout)
    except ValueError:
        return {"ok": False, "error": f"exit {proc.returncode}: {proc.stderr[-500:] or proc.stdout[-500:]}", "seconds": elapsed}
    so = out.get("structured_output")
    ok = (not out.get("is_error")) and isinstance(so, dict) and isinstance(so.get("fit"), (int, float))
    return {"ok": ok, "fit": so.get("fit") if ok else None, "reason": so.get("reason") if ok else None,
            "is_error": out.get("is_error"), "result": out.get("result"), "model_usage": list((out.get("modelUsage") or {}).keys()),
            "cost_usd_list": out.get("total_cost_usd"), "duration_ms": out.get("duration_ms"), "seconds": elapsed,
            **({} if ok else {"error": "no structured fit in response"})}


# ------------------------------------------------------------------ run one configuration
def run(name):
    cfg = CONFIGS[name]
    out = HERE / "runs" / name
    out.mkdir(parents=True, exist_ok=True)
    posts, fres, rows = postings_by_id(), filter_results(), heldout_rows()

    fits_file = HERE / "runs" / cfg.get("fits_from", name) / "fits.jsonl"
    if "fits_from" in cfg:
        fits = {d["id"]: d for d in map(json.loads, open(fits_file, encoding="utf-8"))}
    else:
        done = {d["id"]: d for d in map(json.loads, open(fits_file, encoding="utf-8"))} if fits_file.exists() else {}
        with open(fits_file, "a", encoding="utf-8") as f:
            for r in rows:
                if r["id"] in done:
                    continue
                prompt = PROMPTS[cfg["prompt"]].format(context=context_text(cfg["context"], posts[r["id"]], fres[r["id"]]))
                ans = ask_claude(prompt)
                rec = {"id": r["id"], "config": name, "prompt_id": cfg["prompt"], "context": cfg["context"],
                       "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "model": MODEL, **ans}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                done[r["id"]] = rec
                print(f"{name} {r['id'][:12]:<12} fit={ans.get('fit')!s:<5} {ans['seconds']}s {'' if ans['ok'] else 'ERROR ' + ans.get('error', '')}")
        fits = done

    roles = []
    for r in rows:
        p, fr = posts[r["id"]], fres[r["id"]]
        lab = flt.label_claim("sponsors visas", p["description"] or "")
        sp, tier = SPONSOR_P[lab["label"]]
        role = {"role_id": r["id"], "company": r["board"], "title": p["title"],
                "sponsorship": {"p": sp, "tier": tier, "source": "record"},
                "liveness": {"factor": LIVENESS, "source": "record"},
                "timeline": {"factor": TIMELINE, "source": "your-input"}}
        if fits.get(r["id"], {}).get("ok"):
            role["fit"] = {"p": fits[r["id"]]["fit"], "source": "model-judgment"}
        roles.append(role)
    (out / "roles.json").write_text(json.dumps(roles, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    subprocess.run(["node", str(ROLE_SCORER), str(out / "roles.json"), "--profile", str(HERE / "profile.arjun.json"),
                    "--out-dir", str(out), "--md", str(out / "role-scores.md")], check=True)
    metrics()


# ------------------------------------------------------------------ metrics
def evaluate(name):
    cfg = CONFIGS[name]
    out = HERE / "runs" / name
    scored = {s["role_id"]: s for s in json.load(open(out / "role-scores.json", encoding="utf-8"))["roles"]}
    fres = filter_results()
    fits_file = HERE / "runs" / cfg.get("fits_from", name) / "fits.jsonl"
    fits = {d["id"]: d for d in map(json.loads, open(fits_file, encoding="utf-8"))}
    per = []
    tp = fp = fn = tn = 0
    for r in heldout_rows():
        s = scored[r["id"]]
        rec = s["machine_recommendation"]
        if cfg["filter_gate"] and fres[r["id"]]["verdict"] != "relevant":
            rec = "Skip"
        pred = rec in cfg["relevant_if"]
        gold = r["my_label"] == "relevant"
        tp += pred and gold; fp += pred and not gold; fn += (not pred) and gold; tn += (not pred) and not gold
        per.append({"id": r["id"], "title": s["title"], "gold": r["my_label"], "fit": fits.get(r["id"], {}).get("fit"),
                    "composite": s["composite"], "recommendation": rec, "predicted_relevant": pred})
    n = tp + fp + fn + tn
    return {"config": name, **{k: v for k, v in cfg.items()}, "n": n, "positives": tp + fn,
            "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "accuracy": round((tp + tn) / n, 4), "all_negative_accuracy": round((fp + tn) / n, 4),
            "precision": round(tp / (tp + fp), 4) if tp + fp else None,
            "recall": round(tp / (tp + fn), 4) if tp + fn else None,
            "claude_errors": sum(1 for r in heldout_rows() if not fits.get(r["id"], {}).get("ok")),
            "postings": per}


def metrics():
    done = [c for c in CONFIGS if (HERE / "runs" / c / "role-scores.json").exists()]
    res = [evaluate(c) for c in done]
    (HERE / "metrics.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for m in res:
        print(f"{m['config']:<10} TP {m['tp']} FP {m['fp']} FN {m['fn']} TN {m['tn']}  "
              f"recall {m['recall']}  precision {m['precision']}  accuracy {m['accuracy']}  errors {m['claude_errors']}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("config", choices=list(CONFIGS))
    sub.add_parser("metrics")
    a = ap.parse_args()
    run(a.config) if a.cmd == "run" else metrics()


if __name__ == "__main__":
    main()
