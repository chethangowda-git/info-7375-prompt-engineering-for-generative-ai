"""`python3 evidence/check_links.py`: open every link in packet/*.md and FILTER_NOTES.md and confirm it.

For each link: the target file exists; a #section exists as a heading (GitHub slug); and every phrase
listed for that target in EXPECT (the words that back what the packet says about it) appears in it.
A target with no EXPECT entry FAILS ("not checked"), so no link passes unread.
JS1 lives in the course repository: a GitHub link to branch js1-chethan-g is opened from the local
clone's origin/js1-chethan-g with `git show` (as of its last fetch). GitHub itself is not contacted.
Writes evidence/links-check.json and packet/LINKS.md. Exit 1 if any link fails.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
COURSE = Path.home() / "dev" / "info-prompt"
GH = "https://github.com/chethangowda-git/info-7375-prompt-engineering-for-generative-ai/blob/"
DOCS = sorted((HERE / "packet").glob("[0-9][0-9]-*.md")) + [HERE / "FILTER_NOTES.md"]
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
R = "runs/20261212T093632Z"
REC = "SYNTHETIC-recovery-20261212T093632Z"

# target (relative to this folder, or the GitHub URL without #) -> phrases that back the packet's claims
EXPECT = {
    "../js3-filter-tool-score/FILTER.md": ["Persona: Arjun Mehta", "Version: v1.4", "Senior\" or \"Lead\""],
    "../js3-filter-tool-score/audit/RULE_CHANGES.md": ["# Rule changes after measuring"],
    "../js2-loop-tools-diff/GATE.md": ["## Boards", "| HubSpot | Greenhouse |", "| Analytic Partners | Lever |"],
    "../js2-loop-tools-diff/PERMISSIONS.md": ["boards-api.greenhouse.io", "api.lever.co", "write only to state and jobs"],
    "../js4-plan-evidence-memory/README.md": ["## Language and toolchain", "remembers job postings",
                                              "**0 postings were relevant on either day.**"],
    "../js3-filter-tool-score/README.md": ["of 163 postings collected on 26 November 2026, the filter kept 0"],
    "../js4-plan-evidence-memory/PLAN.md": ["at most 200 requests", "Only I change these", "Stale write"],
    "../js4-plan-evidence-memory/evidence/premortem/PREMORTEM.md": ["lost update", "d90eb17"],
    "../js4-plan-evidence-memory/evidence/MATRIX.md": ["Location / remote", "Work authorization / sponsorship"],
    "../js3-filter-tool-score/SIGNOFF.md": ["Signed or withheld:** Chethan Gowda"],
    "../js4-plan-evidence-memory/SIGNOFF.md": ["Signed: Chethan Gowda GT, Dec 6 2026", "By hand (Dec 6, browser)",
                                               "All 4 showed the job as gone", "The live one closed after the Dec 4 run",
                                               "both come from the same vendor's API"],
    GH + "js1-chethan-g/fall-2026/chethan-t/js1-contract-and-watch/CONTRACT.md":
        ["Written: 2026-10-31, before any code was written or run.", "klaviyo", "Arjun Mehta"],
    "APPROVAL.md": ["Version: v1 (written before the gate is built)", "## 3. Fingerprint", "## 6. Attention budget"],
    "REGISTER.md": ["## Data", "## Never", "## Deferral case", "`PAUSE` file"],
    "ASSIGNMENT.md": ["What this assignment is", "Job-Search Agent 5"],
    "JS5_PROMPT.md": ["PHASE 1. Build on my JS4 agent"],
    "FRICTIONAL.md": ["executed through Claude Code rather than my own terminal", "The assignment text arrived last",
                      "I approved the recovery shortlist knowing both postings were rejected, and the gate acted on it"],
    "FILTER_NOTES.md": ["OPEN 1: check 3", "OPEN 2: evaluation item 6"],
    "gate/redact.py": ["Known limit", "def redact("],
    "gate/run.py": ["def fetch_watcher", "redact.redact(attempt[\"body\"])"],
    "gate/pause.py": ["PAUSE_NAME = \"PAUSE\""],
    "gate/approve.py": ["NOT RECORDED"],
    "gate/check.py": ["def live_recheck", "state/approved/"],
    "gate/core.py": ["def approval_problems", "def decide", "ATTENTION = 10"],
    "gate/evaluate.py": ["ITEMS = ["],
    "gate/demos.py": ["def controlled_failure", "def changed_posting"],
    f"{R}/gate.json": ["\"email\": 4"],
    f"{R}/proposal.md": ["| Sr. Software Engineer | relevant | 0.1 |", "Scores are a model judgment", "b2c6a04c", "d9f95ccdc35d12525373c1268c24e9d11debca5c5abb09890dd397737a642b97"],
    f"{R}/report.md": ["# Run report"],
    "evidence/filter-checks-b2c6a04c.txt": ["check 3: pass; matched []; note not a Senior/Lead title",
                                            "stated years (min_years): 2"],
    "state/approvals/20261212T093632Z.jsonl": ["\"decision\": \"refuse\"", "Stack mismatch"],
    "state/decisions/20261212T093632Z.jsonl": ["\"decision\": \"refuse\""],
    f"state/approvals/{REC}.jsonl": ["\"decision\": \"approve\"", "\"simulated\": false"],
    f"state/decisions/{REC}.jsonl": ["\"decision\": \"act\""],
    "state/approvals/SYNTHETIC-controlled-failure-20261212T093632Z.jsonl": ["\"simulated\": true", "SIMULATED"],
    "controlled-failure/PREDICTION.md": ["HubSpot 5831802", "should refuse it before acting"],
    "controlled-failure/RESULT.md": ["The gate's decision: **refuse**", "| 404 |"],
    "demos/changed-posting/RESULT.md": ["Before the change: **act**", "After changing one title: **refuse**"],
    "evaluation/EVALUATION.md": ["Skip rate: 7/7", "SYNTHETIC-6-from-5990250"],
    "evidence/CLAIMS.md": ["26 claims are supported", "| R8 |", "Orphan claim removed"],
    "evidence/tests-20261214T010612Z.txt": ["130 passed"],
    "evidence/tests-20261214T014847Z.txt": ["132 passed"],
    "evidence/mutations-20261214T031151Z.txt": ["caught: 5 of 5", "baseline (no mutation): 132 passed"],
    "evidence/conformance-20261214T031223Z.txt": ["conformance: 92 files", "all conform", "exit 0"],
    "controlled-failure/REPLAY-after-fix.json": ["\"replay_decision\": \"refuse\"", "REPLAY"],
    "../../../logs/runs/fall-2026-chethangowda-git-1.md": ["INFO 7375 JS5 gate"],
    "review/REVIEW_INPUTS.txt": ["52 files, nothing else", "09-audit-note.md is the stub from commit 665dcdb"],
    "review/REVIEW_PROMPT.txt": ["You have not seen it before."],
    "review/REVIEW_RAW.md": ["I found 17 problems", "the write-policy mismatch"],
    "review/REVIEW.md": ["## Findings", "Chethan's verdict (genuine / false positive)", "| False positive |",
                         "## Chethan's predictions: found or missed", "**Missed as a finding.**",
                         "| 1 | Chethan's one real approval cleared two filter-rejected postings"],
    "packet/LINKS.md": ["# Packet link check", "## All links"],
    "README.md": ["# Job-Search Agent 5: gate, register, run", "## Exact commands", "## What ran"],
    "SOURCES.md": ["# SOURCES: Job-Search Agent 5", "## What Claude contributed"],
    "SIGNOFF.md": ["Sign-off — Job-Search Agent 5", "Cleared by:", "Not checked:", "Signed or withheld:"],
    "review/CHECKS.txt": ["read-only checks of the review's findings"],
}
for n, t in [(1, "Brief"), (2, "Data boundary"), (3, "Action-surface map"), (4, "Plan"), (5, "Gates"),
             (6, "Premortem"), (7, "Evidence"), (8, "Artifact"), (9, "Audit note"), (10, "Decision and transfer reflection")]:
    slug = {1: "brief", 2: "data-boundary", 3: "action-surface-map", 4: "plan", 5: "gates", 6: "premortem",
            7: "evidence", 8: "artifact", 9: "audit-note", 10: "transfer-reflection"}[n]
    EXPECT[f"packet/{n:02d}-{slug}.md"] = [f"# {n}. {t}"]


def slug(heading):
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def read_target(doc, target):
    """-> (key in EXPECT, text or None, how it was opened)"""
    if target.startswith(GH):
        rest = target[len(GH):]
        branch, path = rest.split("/", 1)
        out = subprocess.run(["git", "-C", str(COURSE), "show", f"origin/{branch}:{path}"], capture_output=True, text=True)
        return target, (out.stdout if out.returncode == 0 else None), f"git show origin/{branch}:{path} (local clone)"
    full = (doc.parent / target).resolve()
    try:
        key = str(full.relative_to(HERE))
    except ValueError:
        key = "../" + str(full.relative_to(HERE.parent)) if full.is_relative_to(HERE.parent) else \
              "../../../" + str(full.relative_to(HERE.parents[2]))
    return key, (full.read_text(encoding="utf-8") if full.is_file() else None), "file on disk"


def check():
    rows = []
    for doc in DOCS:
        for text, link in LINK.findall(doc.read_text(encoding="utf-8")):
            target, _, anchor = link.partition("#")
            key, body, how = read_target(doc, target)
            problems = []
            if body is None:
                problems.append("target not found")
            else:
                if anchor and anchor not in {slug(h) for h in re.findall(r"^#+\s+(.*)$", body, re.M)}:
                    problems.append(f"no heading for #{anchor}")
                phrases = EXPECT.get(key)
                if phrases is None:
                    problems.append("not checked: no expected phrase for this target")
                else:
                    problems += [f"missing phrase {p!r}" for p in phrases if p not in body]
            rows.append({"doc": str(doc.relative_to(HERE)), "text": text, "link": link, "target": key, "opened": how,
                         "phrases": EXPECT.get(key), "result": "ok" if not problems else "FAIL", "problems": problems})
    return rows


def render(rows):
    bad = [r for r in rows if r["result"] != "ok"]
    targets = sorted({r["target"] for r in rows})
    L = ["# Packet link check", "", "## Executive summary", "",
         "This page shows that every link in the packet was opened and says what the packet claims it says. A link "
         "is a claim, so each one was checked for three things: the file exists, the named section exists, and the "
         "words that back the claim are in the file. Read it before trusting a link.", "",
         f"- **{len(rows)} links** to **{len(targets)} distinct targets** were opened.",
         f"- **{len(rows) - len(bad)} passed, {len(bad)} failed.**" + ("" if bad else " No link failed."),
         "- The JS1 link points to the course repository on GitHub; it was opened from the local copy of that branch, "
         "not from GitHub.", "",
         "## Run record", "", "| | |", "|---|---|", "| Command | `python3 evidence/check_links.py` |",
         "| Scope | `packet/01-…` to `packet/10-…`, `FILTER_NOTES.md` |",
         "| Method | target exists; `#section` matches a heading; every expected phrase for the target is present |",
         "| Limit | a phrase match shows the backing words are there, not that the whole page is right |", ""]
    if bad:
        L += ["## Failed links", "", "| Document | Link | Problem |", "|---|---|---|"]
        L += [f"| {r['doc']} | `{r['link']}` | {'; '.join(r['problems'])} |" for r in bad]
        L.append("")
    L += ["## All links", "", "| Document | Link text | Target | Phrases checked | Result |", "|---|---|---|---|---|"]
    for r in rows:
        ph = "; ".join(f"“{p}”" for p in (r["phrases"] or [])).replace("|", "/")
        L.append(f"| {r['doc']} | {r['text']} | `{r['link']}` | {ph} | {r['result']} |")
    L.append("")
    return "\n".join(L)


def main():
    rows = check()
    (HERE / "evidence" / "links-check.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")
    (HERE / "packet" / "LINKS.md").write_text(render(rows), encoding="utf-8")
    bad = [r for r in rows if r["result"] != "ok"]
    print(f"{len(rows)} links, {len(bad)} failed")
    for r in bad:
        print(f"  FAIL {r['doc']}: {r['link']} -> {'; '.join(r['problems'])}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
