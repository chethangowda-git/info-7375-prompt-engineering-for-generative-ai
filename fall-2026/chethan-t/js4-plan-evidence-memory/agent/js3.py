"""Load the JS3 agent's filter and scorer from the sibling folder, unchanged.

JS4 does not copy filter.py or score.py: it imports them by path, and every run
records their sha256 so a reader can tell exactly which version ran.
"""

import hashlib
import importlib.util
from pathlib import Path

JS3 = Path(__file__).resolve().parent.parent.parent / "js3-filter-tool-score"
FILTER_PY = JS3 / "filter.py"
SCORE_PY = JS3 / "score" / "score.py"

_cache = {}


def _load(name, path):
    if name not in _cache:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _cache[name] = mod
    return _cache[name]


def filter_module():
    """JS3 filter.py (FILTER.md v1.4): normalize(), evaluate(), sentences(), label_claim()."""
    return _load("js3_filter", FILTER_PY)


def score_module():
    """JS3 score/score.py: PROMPTS, context_text(), ask_claude() (one `claude -p` call)."""
    return _load("js3_score", SCORE_PY)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def provenance():
    return {"filter_py": str(FILTER_PY.relative_to(JS3.parent)), "filter_sha256": sha256(FILTER_PY),
            "filter_version": filter_module().FILTER_VERSION,
            "score_py": str(SCORE_PY.relative_to(JS3.parent)), "score_sha256": sha256(SCORE_PY)}
