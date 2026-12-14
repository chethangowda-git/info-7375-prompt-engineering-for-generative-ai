"""Diff two memory versions. `python3 -m agent.diff state/versions/v0000.json state/versions/v0002.json [--label SEEDED]`"""

import argparse
import json
import sys


def _status(rec):
    return ((rec or {}).get("facts", {}).get("status") or {}).get("value")


def _title(rec):
    return ((rec or {}).get("facts", {}).get("title") or {}).get("value")


def diff(old, new):
    o, n = old.get("postings", {}), new.get("postings", {})
    changed = lambda field: [  # noqa: E731
        {"key": k, "title": _title(n[k]), "old": (o[k]["facts"].get(field) or {}).get("value"),
         "new": (n[k]["facts"].get(field) or {}).get("value")}
        for k in sorted(set(o) & set(n))
        if (o[k]["facts"].get(field) or {}).get("value") != (n[k]["facts"].get(field) or {}).get("value")]
    status = changed("status")
    return {"old_version": old.get("version"), "new_version": new.get("version"),
            "added": [{"key": k, "title": _title(n[k]), "status": _status(n[k])} for k in sorted(set(n) - set(o))],
            "removed": [{"key": k, "title": _title(o[k])} for k in sorted(set(o) - set(n))],
            "status_changed": status, "listed_changed": changed("listed"), "verdict_changed": changed("verdict"),
            "title_changed": changed("title"), "location_changed": changed("location"),
            "fresh_not_true": [s for s in status if s["old"] == "live" and s["new"] == "gone"],
            "boards": {b: {"old": (old.get("boards", {}).get(b) or {}).get("last_status"),
                           "new": (new.get("boards", {}).get(b) or {}).get("last_status")}
                       for b in sorted(set(old.get("boards", {})) | set(new.get("boards", {})))}}


def markdown(d, a, b, label=None):
    tag = f" ({label})" if label else ""
    lines = [f"# Memory diff {a} → {b}{tag}", "", "## Executive summary", "",
             f"This compares two saved versions of the agent's memory of job postings{tag}. It shows which "
             "postings appeared, disappeared from memory, or changed status between them. "
             f"{len(d['added'])} added, {len(d['removed'])} removed, {len(d['status_changed'])} changed status, "
             f"{len(d['fresh_not_true'])} that memory listed as live are now gone by their own check.", "",
             "## Boards", "", "| Board | Before | After |", "|---|---|---|"]
    lines += [f"| {k} | {v['old']} | {v['new']} |" for k, v in d["boards"].items()]
    for name, rows, cols in [("Listed as live in memory, now gone (fresh is not true)", d["fresh_not_true"], ("key", "title", "old", "new")),
                             ("Status changed", d["status_changed"], ("key", "title", "old", "new")),
                             ("Listed on the board changed", d["listed_changed"], ("key", "title", "old", "new")),
                             ("Verdict changed", d["verdict_changed"], ("key", "title", "old", "new")),
                             ("Title changed", d["title_changed"], ("key", "title", "old", "new")),
                             ("Location changed", d["location_changed"], ("key", "title", "old", "new")),
                             ("Added", d["added"], ("key", "title", "status")),
                             ("Removed from memory", d["removed"], ("key", "title"))]:
        lines += ["", f"## {name} ({len(rows)})", ""]
        if rows:
            lines += ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
            lines += ["| " + " | ".join(str(r.get(c)).replace("|", "/") for c in cols) + " |" for r in rows]
        else:
            lines.append("None.")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--label")
    a = ap.parse_args(argv)
    old, new = (json.loads(open(p, encoding="utf-8").read()) for p in (a.old, a.new))
    sys.stdout.write(markdown(diff(old, new), f"v{old['version']:04d}", f"v{new['version']:04d}", a.label))


if __name__ == "__main__":
    main()
