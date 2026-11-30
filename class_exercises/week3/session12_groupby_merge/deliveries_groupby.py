"""Session 12, slide 6 "Your turn": groupby on the real file (no loops).

This is a practice drill, not part of the Dugout package. It only reads Dugout's
data/deliveries.csv (last season, 7,672 balls).

    python deliveries_groupby.py
"""

from pathlib import Path

import pandas as pd

DELIVERIES = Path(__file__).resolve().parents[3] / "data" / "deliveries.csv"

deliveries = pd.read_csv(DELIVERIES)

# 1. Runs each team scored across the season (extras included: they are on the scoreboard)
team_runs = deliveries.groupby("batting_team")["total_runs"].sum().sort_values(ascending=False)
print("--- 1. Runs per team")
print(team_runs)

# 2. Per batter: runs, balls faced (legal balls only) and matches played
batters = deliveries.groupby("batter").agg(
    runs=("runs_off_bat", "sum"),
    balls_faced=("legal_ball", "sum"),
    matches=("match_id", "nunique"),
).sort_values("runs", ascending=False)
print("\n--- 2. Batters (top 10 by runs)")
print(batters.head(10))

# 3. Which bowler conceded the most? Off the bat, wides and no-balls only:
#    byes and leg byes went past the bat and are not the bowler's fault.
deliveries["bowler_conceded"] = deliveries["runs_off_bat"] + deliveries["wides"] + deliveries["noballs"]
conceded = deliveries.groupby("bowler")["bowler_conceded"].sum().sort_values(ascending=False)
print("\n--- 3. Most runs conceded")
print(conceded.head(5))
