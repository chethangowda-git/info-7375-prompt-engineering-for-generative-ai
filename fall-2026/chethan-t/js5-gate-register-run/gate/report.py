"""Human view of one proposal (and of one gate decision). The JSON in state/ is the source of truth."""


def _cut(s, n=90):
    s = str(s if s is not None else "").replace("\n", " ").replace("|", "/")
    return s if len(s) <= n else s[: n - 1] + "…"


def commands(path, fp):
    return ["```bash",
            "# approve (only Chethan; type your name and the fingerprint you reviewed)",
            f'python3 -m gate.approve {path} --approver "Chethan" --fingerprint {fp}',
            "# or refuse",
            f'python3 -m gate.approve {path} --approver "Chethan" --fingerprint {fp} --refuse --reason "<why>"',
            "# then let the gate re-check every posting through the board API and decide",
            f"python3 -m gate.check {path}",
            "```"]


def render_proposal(p, path):
    n, label = len(p["shortlist"]), p["label"]
    tag = "" if label == "REAL" else f" ({label})"
    L = [f"# Proposal{tag}: {p['proposal_id']}", "", "## Executive summary", ""]
    if label != "REAL":
        L += [f"**This proposal is {label}: it was made by hand for a test, not by the agent from a run.**", ""]
    L += [f"This is the shortlist the job-search agent proposes from its run on {p['scope']['run_date']}, waiting "
          "for Chethan's yes or no. Nothing happens until he approves it, and his approval covers exactly these "
          "postings: if any one of them changes, the approval stops counting.", ""]
    if n == 0:
        L += [f"- **The shortlist is empty.** Of {p['counts']['postings']} postings, none passed every filter check "
              "with its location and sponsorship claims confirmed.", ""]
    else:
        L += [f"- **{n} posting{'s' if n != 1 else ''}** {'are' if n != 1 else 'is'} proposed (one review covers at most 10).", ""]
    L += [f"- {p['counts']['deferred']} postings are deferred (not yet) and {p['counts']['escalate']} need the "
          f"school's international student office (DSO); {p['counts']['skipped']} were skipped by the filter.", "",
          "## Record", "", "| | |", "|---|---|",
          f"| Label | {label} |", f"| Proposal id | {p['proposal_id']} |", f"| Run | {p['run_id']} |",
          f"| Built (UTC) | {p['built_at']} |",
          f"| Scope | boards {', '.join(p['scope']['boards'])}; run date {p['scope']['run_date']} |",
          f"| Fingerprint (SHA-256) | `{p['fingerprint']}` |",
          "| Expires | 24 hours after approval, or at the next run, whichever comes first |", "",
          "## Shortlist", ""]
    if n:
        L += ["| Board | Id | Title | Verdict | Score | URL |", "|---|---|---|---|---:|---|"]
        L += [f"| {x['board']} | {x['id']} | {_cut(x['title'], 60)} | {x['verdict']} | "
              f"{x['score'] if x.get('score') is not None else '—'} | {x['url']} |" for x in p["shortlist"]]
        if any(x.get("score") is not None for x in p["shortlist"]):
            L += ["", "Scores are a model judgment (claude -p fit, JS3 scorer B0); they rank, they do not decide."]
    else:
        L += ["(empty)"]
    L += ["", "## Not yet (deferred)", ""]
    L += [f"- {d['board']} {d['id']} {_cut(d['title'], 60)}: {d['reason']}" for d in p["deferred"]] or ["- none"]
    L += ["", "## Someone else (DSO)", ""]
    L += [f"- {e['board']} {e['id']} {_cut(e['title'], 60)}: " + "; ".join(f"{w['reason']} (\"{w['quote']}\")" for w in e["why"])
          for e in p["escalate"]] or ["- none"]
    L += ["", "## What Chethan types", ""] + commands(path, p["fingerprint"]) + [""]
    return "\n".join(L)
