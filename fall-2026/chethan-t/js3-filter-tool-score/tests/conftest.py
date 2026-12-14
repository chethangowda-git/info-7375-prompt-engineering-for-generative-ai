import sys
from pathlib import Path

# filter.py lives one level up; wrong_versions.py lives here.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
