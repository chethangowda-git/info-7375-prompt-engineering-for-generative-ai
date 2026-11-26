"""`python3 make_sheets.py` — build Chethan's blank audit and label sheets from results.json.

Writes (verdict/label columns are left EMPTY on purpose — they are Chethan's):
  audit/audit_sheet.csv   id, board, title, url, filter_verdict, failed_check, matched_words, my_verdict, my_note
  audit/sampling.json     seed, method, population sizes, and which group each row came from
  labels/label_sheet.csv  id, board, title, url, split, my_label
  labels/split.json       seed, method, and the dev / heldout ids

Audit sample (seed AUDIT_SEED):
  1. random rejects: AUDIT_RANDOM_REJECTS drawn without replacement from all
     rejected postings (sorted by board, id first, so the draw is reproducible);
     this is the group the error rate is computed on.
  2. closest calls: every rejected posting that failed exactly one check
     (added after the random group; a posting already drawn is not repeated).
  3. random kept: up to AUDIT_KEPT drawn from relevant postings.

Label sample (seed LABEL_SEED), drawn independently of the audit sample, so the
two can overlap:
  all relevant postings (up to LABEL_TARGET // 2), then all closest calls, then
  random other rejects until LABEL_TARGET. Each group is shuffled and dealt
  alternately into dev / heldout, so both splits get the same mix.
"""

import csv
import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT_SEED = 7375
LABEL_SEED = 7376
AUDIT_RANDOM_REJECTS = 30
AUDIT_KEPT = 10
LABEL_TARGET = 40

AUDIT_COLUMNS = ["id", "board", "title", "url", "filter_verdict", "failed_check", "matched_words",
                 "my_verdict", "my_note"]
LABEL_COLUMNS = ["id", "board", "title", "url", "split", "my_label"]


def _key(p):
    return (p["board"], p["id"])


def failed_check_text(p):
    names = {c["check"]: c["name"] for c in p["checks"]}
    return "; ".join(f"{n} {names[n]}" for n in p["failed_checks"])


def matched_words_text(p):
    out = []
    for c in p["checks"]:
        if c["matched"]:
            s = f"check {c['check']}: {', '.join(c['matched'])}"
            if c["check"] == 3 and c.get("note"):
                s += f" ({c['note']})"
            out.append(s)
    return " | ".join(out)


def audit_rows(postings):
    rng = random.Random(AUDIT_SEED)
    rejects = sorted((p for p in postings if p["verdict"] == "rejected"), key=_key)
    kept = sorted((p for p in postings if p["verdict"] == "relevant"), key=_key)
    random_rejects = rng.sample(rejects, min(AUDIT_RANDOM_REJECTS, len(rejects)))
    closest = [p for p in rejects if len(p["failed_checks"]) == 1]
    random_kept = rng.sample(kept, min(AUDIT_KEPT, len(kept)))

    rows, seen = [], set()
    for p in random_rejects + closest + random_kept:
        if _key(p) in seen:
            continue
        seen.add(_key(p))
        rows.append({"id": p["id"], "board": p["board"], "title": p["title"], "url": p["url"],
                     "filter_verdict": p["verdict"], "failed_check": failed_check_text(p),
                     "matched_words": matched_words_text(p), "my_verdict": "", "my_note": ""})
    groups = {"random_rejects": [p["id"] for p in random_rejects],
              "closest_calls": [p["id"] for p in closest],
              "random_kept": [p["id"] for p in random_kept]}
    population = {"rejected": len(rejects), "relevant": len(kept), "closest_calls": len(closest)}
    return rows, groups, population


def label_rows(postings):
    rng = random.Random(LABEL_SEED)
    kept = sorted((p for p in postings if p["verdict"] == "relevant"), key=_key)
    rejects = sorted((p for p in postings if p["verdict"] == "rejected"), key=_key)
    closest = [p for p in rejects if len(p["failed_checks"]) == 1]
    others = [p for p in rejects if len(p["failed_checks"]) != 1]

    take_kept = rng.sample(kept, min(LABEL_TARGET // 2, len(kept)))
    take_closest = rng.sample(closest, min(LABEL_TARGET - len(take_kept), len(closest)))
    room = LABEL_TARGET - len(take_kept) - len(take_closest)
    take_others = rng.sample(others, min(room, len(others)))

    split, turn = {}, 0
    for group in (take_kept, take_closest, take_others):
        g = group[:]
        rng.shuffle(g)
        for p in g:
            split[_key(p)] = "dev" if turn % 2 == 0 else "heldout"
            turn += 1
    chosen = take_kept + take_closest + take_others
    rows = sorted(({"id": p["id"], "board": p["board"], "title": p["title"], "url": p["url"],
                    "split": split[_key(p)], "my_label": ""} for p in chosen),
                  key=lambda r: (r["split"] != "dev", r["board"], r["id"]))
    groups = {"kept": [p["id"] for p in take_kept], "closest_calls": [p["id"] for p in take_closest],
              "other_rejects": [p["id"] for p in take_others],
              "dev": [r["id"] for r in rows if r["split"] == "dev"],
              "heldout": [r["id"] for r in rows if r["split"] == "heldout"]}
    return rows, groups


def write_csv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    results_path = HERE / "results.json"
    raw = results_path.read_bytes()
    results = json.loads(raw)
    source = {"results_file": "results.json", "results_sha256": hashlib.sha256(raw).hexdigest(),
              "filter_version": results["filter_version"], "filter_run_at": results["run_at"]}

    a_rows, a_groups, population = audit_rows(results["postings"])
    write_csv(HERE / "audit" / "audit_sheet.csv", AUDIT_COLUMNS, a_rows)
    write_json(HERE / "audit" / "sampling.json", {
        **source, "seed": AUDIT_SEED, "random_rejects_requested": AUDIT_RANDOM_REJECTS,
        "kept_requested": AUDIT_KEPT, "population": population, "rows": len(a_rows), "groups": a_groups,
        "method": "random.Random(seed).sample over rejects sorted by (board, id); then every reject "
                  "with exactly one failed check; then random.Random(same rng).sample over relevant. "
                  "Error rate uses the random_rejects group only."})

    l_rows, l_groups = label_rows(results["postings"])
    write_csv(HERE / "labels" / "label_sheet.csv", LABEL_COLUMNS, l_rows)
    write_json(HERE / "labels" / "split.json", {
        **source, "seed": LABEL_SEED, "target": LABEL_TARGET, "rows": len(l_rows), "groups": l_groups,
        "method": "all relevant (up to target/2), all closest calls, then random other rejects up to "
                  "target; each group shuffled and dealt alternately into dev / heldout."})

    print(f"audit/audit_sheet.csv   {len(a_rows)} rows  (random rejects {len(a_groups['random_rejects'])}, "
          f"closest calls {len(a_groups['closest_calls'])}, random kept {len(a_groups['random_kept'])}; "
          f"seed {AUDIT_SEED})")
    print(f"labels/label_sheet.csv  {len(l_rows)} rows  (dev {len(l_groups['dev'])}, "
          f"heldout {len(l_groups['heldout'])}; kept {len(l_groups['kept'])}, "
          f"closest {len(l_groups['closest_calls'])}, other rejects {len(l_groups['other_rejects'])}; "
          f"seed {LABEL_SEED})")


if __name__ == "__main__":
    main()
