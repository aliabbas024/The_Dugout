"""Lab 3 (Week 1, Session 3), Part B: what csv.DictReader gives you.

    python read_players.py

Reads the Dugout player file, but only to show the csv module: every value arrives as text.
"""

import csv
from pathlib import Path

PLAYERS_CSV = Path(__file__).resolve().parents[3] / "data" / "players.csv"

with open(PLAYERS_CSV, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row)
        print("credits is", type(row["credits"]).__name__, repr(row["credits"]))
        print("after float():", float(row["credits"]) + 1)
        break
