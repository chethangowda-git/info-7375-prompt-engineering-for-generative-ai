"""report.md for one run (PLAN.md step 6), plus its own 6 -> done check."""

import json
import re
from collections import Counter
from pathlib import Path

from . import checks as K

CLAIMS = ("live", "new", "location", "work_authorization", "pay", "remembered_live")


def _cut(s, n=140):
    s = str(s if s is not None else "").replace("\n", " ").replace("|", "/")
    return s if len(s) <= n else s[: n - 1] + "…"


def render(rec, trace, check_rows, mem, diff_md):
    truth = K.recount(trace)
    claimed = {f["field"]: f for f in rec.get("summary_check", [])}
    by_claim = {c: Counter(r["result"] for r in check_rows if r["claim"] == c) for c in CLAIMS}
    fails = [r for r in check_rows if r["result"] == "fail"]
    gone = [r for r in check_rows if r["claim"] in ("live", "remembered_live") and r["result"] == "fail"]
    baseline = rec["memory"]["read_version"] == 0 and not mem.get("postings")
    boards = rec["boards"]
    mem_line = f"version {rec['memory']['read_version']} → {rec['memory']['final_version']}"

    L = [f"# Run report: {rec['label']} ({rec['run_id']})", "", "## Executive summary", ""]
    if rec["stopped"]:
        L += [f"This run **stopped**: {rec['stopped']}. Nothing below is a finding about postings.", ""]
    else:
        L += [f"This is the report of one run of the job-search agent on {rec['started_at'][:10]}. It fetched "
              f"{truth['postings']} postings from {sum(1 for b in boards.values() if b['status'] in ('collected', 'partial'))} "
              f"of {len(boards)} boards, filtered them for the persona, checked each claim it makes about them, "
              f"and saved what it saw to its memory ({mem_line}). Read it to see what is relevant, what the checks "
              "caught, and what the agent could not tell.", "",
              f"- {truth['relevant']} postings passed the filter, {truth['rejected']} were rejected, "
              f"{truth['cannot_tell']} could not be judged.",
              f"- {len(fails)} claim checks failed and are listed under *Flagged*; "
              f"{sum(1 for r in check_rows if r['result'] == 'cannot_tell')} came back *cannot tell*.",
              f"- {len(gone)} postings were reported live by a list or by memory but their own check said gone.",
              ("- This is the **first run (baseline)**: every posting is new to memory, so no \"new\" posting is "
               "reported as news." if baseline else f"- {truth['new']} postings are new to memory."), ""]
        if rec["premortem_trigger"]:
            L += ["- The premortem was triggered on purpose in this run: both watchers read the same memory "
                  "version before either saved. See *Memory* for what happened.", ""]

    L += ["## Run record", "", "| | |", "|---|---|",
          f"| Run id | {rec['run_id']} |", f"| Label | {rec['label']} |",
          f"| Started / finished (UTC) | {rec['started_at']} / {rec['finished_at']} |",
          f"| Memory | {mem_line} |", f"| Premortem trigger | {rec['premortem_trigger']} |",
          f"| Budget used | network {rec['budget']['network']}, claude {rec['budget']['claude']}, seconds {rec['budget']['seconds']} |",
          f"| Filter | JS3 filter.py {rec['js3']['filter_version']} sha256 {rec['js3']['filter_sha256'][:12]}… |",
          f"| Scorer | JS3 score.py sha256 {rec['js3']['score_sha256'][:12]}… (B0, only for filter-relevant postings) |", ""]

    L += ["## Boards", "", "| Board | Watcher | Status | Postings | Board's own total | Note |", "|---|---|---|---:|---:|---|"]
    L += [f"| {n} | {b['watcher']} | {b['status']} | {b['count']} | {b['total']} | {_cut(b['reason'])} |" for n, b in boards.items()]

    L += ["", "## Counts", "", "Recounted from `trace.jsonl`. The middle column is what `summary.json` claimed; "
          "a claimed number that does not equal the recount is dropped and flagged.", "",
          "| Field | Recount | Summary claimed | Check |", "|---|---:|---:|---|"]
    for f in ("postings", "relevant", "rejected", "cannot_tell", "new"):
        c = claimed.get(f, {})
        L.append(f"| {f} | {truth[f]} | {c.get('claimed', '—') if c.get('result') == 'pass' else '(dropped)'} | {c.get('result', '—')} |")
    L.append(f"| by_board | {json.dumps(truth['by_board'])} | | {claimed.get('by_board', {}).get('result', '—')} |")

    L += ["", "## Checks", "", "| Claim | pass | fail | cannot tell |", "|---|---:|---:|---:|"]
    L += [f"| {c} | {by_claim[c]['pass']} | {by_claim[c]['fail']} | {by_claim[c]['cannot_tell']} |" for c in CLAIMS]

    L += ["", "## Flagged", ""]
    flagged = list(rec["flags"]) + [f"watcher {w}: {e}" for w, es in rec["watcher_errors"].items() for e in es]
    flagged += [f"control probe {c['url']}: expected gone, got {c['result']} ({c['reason']})"
                for c in rec.get("controls", []) if c["outcome"] != "as expected"]
    flagged += [f"edge {e['edge']} failed: {e['detail']}" for e in rec["edges"] if e["result"] == "fail"]
    L += [f"- {x}" for x in flagged] or ["- No run-level flags."]
    L += ["", f"Failed claim checks ({len(fails)}):", ""]
    if fails:
        L += ["| Posting | Title | Claim | Claimed | Why the check failed | Evidence |", "|---|---|---|---|---|---|"]
        L += [f"| {r['key']} | {_cut(r['title'], 50)} | {r['claim']} | {_cut(r['claim_value'], 60)} | {_cut(r['reason'])} | {_cut(r['evidence'])} |"
              for r in fails]
    else:
        L.append("None.")

    rel = [r for r in trace if r["verdict"] == "relevant"]
    L += ["", f"## Relevant postings ({len(rel)})", ""]
    if rel:
        L += ["| Posting | Title | Location | Fit (model judgment) |", "|---|---|---|---|"]
        L += [f"| {r['key']} | {_cut(r['title'], 60)} | {_cut(r['location'], 40)} | "
              f"{(r['score'] or {}).get('fit')} — {_cut((r['score'] or {}).get('reason') or (r['score'] or {}).get('error'), 80)} |" for r in rel]
    else:
        L.append("None passed all six filter checks.")

    ct = [r for r in check_rows if r["result"] == "cannot_tell" and r["claim"] == "work_authorization"]
    L += ["", f"## Work authorization: needs a human read ({len(ct)})", "",
          "FILTER.md check 5 found no exclusion phrase, but the text talks about sponsorship, visas, "
          "authorization or citizenship. The agent does not decide these.", ""]
    if ct:
        L += ["| Posting | Title | Sentence |", "|---|---|---|"]
        L += [f"| {r['key']} | {_cut(r['title'], 50)} | {_cut(r['evidence'], 200)} |" for r in ct]

    m = rec["memory"]
    L += ["", "## Memory", "", f"Read version {m['read_version']}; final version {m['final_version']}. "
          "Every write attempt this run, from `state/writes.log`:", "",
          "| At | Writer | Attempt | Built from (expected) | On disk (found) | Result | Version after |", "|---|---|---|---:|---:|---|---:|"]
    L += [f"| {e['at']} | {e['writer']} | {e['attempt']} | {e['expected']} | {e['found']} | {e['result']} | {e['version_after']} |"
          for e in m["write_log_this_run"]]
    L += ["", f"Saves: `{json.dumps(m['saves'])}`"]
    if diff_md:
        head = next((ln for ln in diff_md.splitlines() if " added, " in ln), "")
        L += ["", "## Diff", "", f"See `diff.md`. {head}"]

    L += ["", "## Control probes (deliberate break)", "",
          "Posting ids that do not exist, sent to the real board APIs. The liveness rule must call them gone.", "",
          "| URL | HTTP | Result | Outcome |", "|---|---:|---|---|"]
    L += [f"| {c['url']} | {c['http_status']} | {c['result']} | {c['outcome']} |" for c in rec.get("controls", [])]

    L += ["", "## Handoffs (edges)", "", "| Edge | Condition | Result | Detail |", "|---|---|---|---|"]
    L += [f"| {e['edge']} | {_cut(e['condition'], 200)} | {e['result']} | {_cut(json.dumps(e['detail']) if not isinstance(e['detail'], str) else e['detail'], 200)} |"
          for e in rec["edges"]]

    L += ["", "## Not checked by this run", "",
          "- Whether a filter-rejected posting is in fact wrong for the persona (that is the label sheet's job, JS3).",
          "- Pay outside USD, and pay stated only as text without a $ sign.",
          "- Anything the posting says only in an image or attachment.",
          "- Sponsorship: the check-5 phrase list both makes and (for exclusions) checks the claim; only the wider "
          "word scan is a different rule."]
    return "\n".join(L) + "\n"


def self_check(md, run_dir):
    """6 -> done: the report's Counts equal a recount of trace.jsonl on disk; every failed check is listed."""
    rows = [json.loads(l) for l in (Path(run_dir) / "trace.jsonl").read_text().splitlines()] \
        if (Path(run_dir) / "trace.jsonl").exists() else []
    truth = K.recount(rows)
    bad = []
    for f in ("postings", "relevant", "rejected", "cannot_tell", "new"):
        m = re.search(rf"^\| {f} \| (\d+) \|", md, re.MULTILINE)
        if rows and (not m or int(m.group(1)) != truth[f]):
            bad.append(f"{f}: report {m.group(1) if m else 'missing'} vs trace {truth[f]}")
    checks_file = Path(run_dir) / "checks.jsonl"
    fails = [json.loads(l) for l in checks_file.read_text().splitlines() if '"result": "fail"' in l] if checks_file.exists() else []
    missing = [f["key"] for f in fails if f["key"] not in md]
    if missing:
        bad.append(f"{len(missing)} failed checks not listed under Flagged")
    return (not bad), ("report counts equal the trace recount; all failed checks listed" if not bad else "; ".join(bad))
