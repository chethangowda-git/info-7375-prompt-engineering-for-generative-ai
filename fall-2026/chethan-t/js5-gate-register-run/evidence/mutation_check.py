"""`python3 evidence/mutation_check.py`: break the gate on purpose, 5 ways, and record which tests catch each break.

The 5 mutations are the ones named in commit 55d092d's message (Dec 12, output not saved then):
expiry 25h, attention 11, no newer-run expiry, no gone refusal, SIMULATED allowed on REAL.

Each runs in a fresh temporary copy of agent/, gate/, tests/ and config/, placed next to links to the
real ../js3-filter-tool-score and ../js4-plan-evidence-memory (the tests read them). The working folder
is never changed. A mutation is applied by literal replacement and must match exactly once, or the
script stops: in the Dec 12 scratch run two patterns silently changed nothing (FRICTIONAL 6).
An unmutated baseline must pass first. A mutation is CAUGHT if at least one test fails.
Writes evidence/mutations-<UTC time>.txt and .json. No network. Exit 1 unless every mutation is caught.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
COPY = ["agent", "gate", "tests", "config"]
SIBLINGS = ["js3-filter-tool-score", "js4-plan-evidence-memory"]

MUTATIONS = [
    ("expiry 25h", "gate/core.py",
     "EXPIRY = timedelta(hours=24)", "EXPIRY = timedelta(hours=25)"),
    ("attention 11", "gate/core.py",
     "ATTENTION = 10 ", "ATTENTION = 11 "),
    ("no newer-run expiry", "gate/core.py",
     "    if newer_run:\n        bad.append(f\"expired: a newer run exists",
     "    if False:\n        bad.append(f\"expired: a newer run exists"),
    ("no gone refusal", "gate/core.py",
     "        if r[\"result\"] == \"gone\":\n            refuse.append(f\"gone:",
     "        if False:\n            refuse.append(f\"gone:"),
    ("SIMULATED allowed on REAL", "gate/core.py",
     "    if approval.get(\"simulated\") and proposal.get(\"label\") != \"SYNTHETIC\":",
     "    if False:"),
]


def run_tests(folder):
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rf", "tests"],
                         cwd=folder, capture_output=True, text=True,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    text = out.stdout + out.stderr
    summary = (text.strip().splitlines() or [""])[-1]
    failed = sorted(set(re.findall(r"^FAILED (\S+)", text, re.M)))
    return out.returncode, summary, failed


def fresh_copy(tmp):
    root = Path(tmp) / "chethan-t"
    js5 = root / "js5-gate-register-run"
    js5.mkdir(parents=True)
    for name in COPY:
        shutil.copytree(HERE / name, js5 / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for name in SIBLINGS:
        (root / name).symlink_to(HERE.parent / name)
    return js5


def main():
    ran_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        base = fresh_copy(Path(tmp) / "baseline")
        code, summary, failed = run_tests(base)
        baseline = {"exit": code, "summary": summary, "failed": failed}
    if code != 0:
        print("baseline does not pass; no mutation run:", summary)
        return 2
    for name, rel, old, new in MUTATIONS:
        with tempfile.TemporaryDirectory() as tmp:
            js5 = fresh_copy(Path(tmp) / "m")
            f = js5 / rel
            src = f.read_text(encoding="utf-8")
            n = src.count(old)
            if n != 1:
                print(f"mutation {name!r}: pattern found {n} times, expected 1; stopping")
                return 2
            f.write_text(src.replace(old, new), encoding="utf-8")
            code, summary, failed = run_tests(js5)
        results.append({"mutation": name, "file": rel, "replaced": old, "with": new, "exit": code,
                        "summary": summary, "failing_tests": failed, "caught": code != 0 and bool(failed)})
    caught = sum(r["caught"] for r in results)
    rec = {"ran_at": ran_at, "command": "python3 evidence/mutation_check.py", "python": sys.version.split()[0],
           "baseline": baseline, "mutations": results, "caught": f"{caught} of {len(results)}"}
    stamp = ran_at.replace("-", "").replace(":", "")
    (HERE / "evidence" / f"mutations-{stamp}.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    L = [f"ran {ran_at}: python3 evidence/mutation_check.py (gate/core.py mutated in a temporary copy; no network)",
         f"baseline (no mutation): {baseline['summary']}", ""]
    for r in results:
        L.append(f"{'CAUGHT' if r['caught'] else 'NOT CAUGHT'}  {r['mutation']}: {r['summary']}")
        L += [f"    failed: {t}" for t in r["failing_tests"]]
    L += ["", f"caught: {caught} of {len(results)}"]
    (HERE / "evidence" / f"mutations-{stamp}.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if caught == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
