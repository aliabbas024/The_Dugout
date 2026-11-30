"""Lets these scripts import the ali_dugout package when run as python scripts/labs/<file>.py."""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
