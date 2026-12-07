"""Make a PRACTICE match 13 so the scoring code can be tried on a 13th match.

This is NOT the official final. It is invented: two real squads from data/players.csv,
ball-by-ball play from a seeded random number generator, written in the same Cricsheet
format as data/matches/. It is saved to data/practice/, which nothing else reads, so it
can never change the league table. When the real match_13.json arrives, put that in
data/matches/ instead.

    python scripts/make_practice_match.py
    python score.py data/practice/match_13_practice.json
"""

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "practice" / "match_13_practice.json"
HOME, AWAY = "Multan Sultans", "Islamabad United"
rng = random.Random(13)


def squad(franchise):
    rows = [r for r in csv.DictReader(open(ROOT / "data" / "players.csv", encoding="utf-8")) if r["franchise"] == franchise]
    by_role = {role: sorted((r for r in rows if r["role"] == role), key=lambda r: -float(r["credits"])) for role in ("WK", "BAT", "AR", "BOWL")}
    xi = by_role["WK"][:1] + by_role["BAT"][:4] + by_role["AR"][:2] + by_role["BOWL"][:4]
    batting_order = [p["name"] for p in xi]
    bowlers = [p["name"] for p in by_role["BOWL"][:4] + by_role["AR"][:1]]
    return batting_order, bowlers


def innings(batting, bowling_bowlers, fielders, target=None):
    overs, wickets, total = [], 0, 0
    striker, non_striker, next_in = batting[0], batting[1], 2
    spell = {b: 0 for b in bowling_bowlers}
    last_bowler = None
    for over_no in range(20):
        bowler = rng.choice([b for b in bowling_bowlers if spell[b] < 4 and b != last_bowler])
        spell[bowler] += 1
        last_bowler = bowler
        deliveries, legal = [], 0
        while legal < 6:
            ball = {"actual_delivery": f"{over_no}.{legal + 1}", "batter": striker, "bowler": bowler, "non_striker": non_striker}
            r = rng.random()
            if r < 0.02:  # wide
                ball["extras"] = {"wides": 1}
                ball["runs"] = {"batter": 0, "extras": 1, "total": 1}
                total += 1
                deliveries.append(ball)
                if target and total >= target:
                    break
                continue
            legal += 1
            if r < 0.07 and wickets < 10:  # wicket
                kind = rng.choices(["caught", "bowled", "lbw", "run out"], [60, 20, 12, 8])[0]
                w = {"player_out": striker, "kind": kind}
                if kind in ("caught", "run out"):
                    w["fielders"] = [{"name": rng.choice(fielders)}]
                ball["runs"] = {"batter": 0, "extras": 0, "total": 0}
                ball["wickets"] = [w]
                deliveries.append(ball)
                wickets += 1
                if wickets == 10:
                    break
                striker = batting[next_in]
                next_in += 1
                continue
            runs = rng.choices([0, 1, 2, 3, 4, 6], [36, 33, 9, 1, 13, 8])[0]
            ball["runs"] = {"batter": runs, "extras": 0, "total": runs}
            deliveries.append(ball)
            total += runs
            if runs % 2:
                striker, non_striker = non_striker, striker
            if target and total >= target:
                break
        overs.append({"over": over_no, "deliveries": deliveries})
        striker, non_striker = non_striker, striker
        if wickets == 10 or (target and total >= target):
            break
    return overs, total, wickets


home_bat, home_bowl = squad(HOME)
away_bat, away_bowl = squad(AWAY)
first, first_runs, first_wkts = innings(home_bat, away_bowl, away_bat)
second, second_runs, second_wkts = innings(away_bat, home_bowl, home_bat, target=first_runs + 1)
if second_runs > first_runs:
    outcome = {"winner": AWAY, "by": {"wickets": 10 - second_wkts}}
elif second_runs < first_runs:
    outcome = {"winner": HOME, "by": {"runs": first_runs - second_runs}}
else:
    outcome = {"result": "tie"}

match = {
    "meta": {"data_version": "practice-not-official", "created": "2026-12-07", "revision": 1,
             "note": "Invented practice match for testing. Not the real PSL final."},
    "info": {
        "balls_per_over": 6, "city": "Lahore", "dates": ["2026-12-07"],
        "event": {"name": "Pakistan Super League (PRACTICE)", "match_number": 13},
        "gender": "male", "match_type": "T20", "overs": 20, "outcome": outcome,
        "players": {HOME: home_bat, AWAY: away_bat}, "teams": [HOME, AWAY],
    },
    "innings": [
        {"team": HOME, "overs": first},
        {"team": AWAY, "overs": second},
    ],
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(match, indent=1), encoding="utf-8")
print(f"{OUT.relative_to(ROOT)}: {HOME} {first_runs}/{first_wkts}, {AWAY} {second_runs}/{second_wkts} -> {outcome}")
