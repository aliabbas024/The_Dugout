"""Generate PLACEHOLDER data in the same format as the course files.

The real Week 3 data pack now lives in data/. This script only ever writes into
data/placeholder/, so running it can never overwrite the real course files. Everything
here is seeded, so running it twice gives identical files.

    python scripts/generate_data.py
"""

import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ali_dugout.loader import load_players  # noqa: E402
from ali_dugout.models import FantasyTeam  # noqa: E402
from ali_dugout.rules import broken_rule_names  # noqa: E402

DATA = ROOT / "data" / "placeholder"
rng = random.Random(2026)

FRANCHISES = [
    ("LQ", "Lahore Qalandars"),
    ("KK", "Karachi Kings"),
    ("IU", "Islamabad United"),
    ("MS", "Multan Sultans"),
    ("PZ", "Peshawar Zalmi"),
    ("QG", "Quetta Gladiators"),
    ("HK", "Hyderabad Kingsmen"),
    ("RP", "Rawalpindiz"),
]
# (WK, BAT, AR, BOWL) per franchise -> totals 15 / 47 / 22 / 58 = 142 players
MIX = [(2, 6, 3, 7)] * 6 + [(2, 6, 2, 8), (1, 5, 2, 8)]
ROLE_WORD = {"WK": "Keeper", "BAT": "Batter", "AR": "AllRounder", "BOWL": "Bowler"}
CREDIT_RANGE = {"WK": (6.5, 9.5), "BAT": (7.0, 11.0), "AR": (7.0, 10.5), "BOWL": (6.5, 10.0)}


def make_players():
    rows, n = [], 0
    for (code, franchise), mix in zip(FRANCHISES, MIX):
        for role, how_many in zip(("WK", "BAT", "AR", "BOWL"), mix):
            for i in range(1, how_many + 1):
                n += 1
                low, high = CREDIT_RANGE[role]
                rows.append(
                    {
                        "player_id": f"P{n:03d}",
                        "name": f"{code} {ROLE_WORD[role]} {i}",
                        "role": role,
                        "franchise": franchise,
                        "credits": round(rng.uniform(low, high) * 2) / 2,
                    }
                )
    with open(DATA / "players.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["player_id", "name", "role", "franchise", "credits"])
        writer.writeheader()
        writer.writerows(rows)


# --- teams --------------------------------------------------------------------------------


def build(players, ids, name, owner, captain=0, vice=1):
    team = FantasyTeam(name, owner)
    for pid in ids:
        team.add_player(players[pid])
    team.set_captain(
        players[ids[captain]] if captain is not None else None,
        players[ids[vice]] if vice is not None else None,
    )
    return team


def pick(pool, role, count):
    return [p.player_id for p in rng.sample([p for p in pool if p.role == role], count)]


def attempt(players, shape, name, owner, expected, tries=20000):
    """Random search until a team with exactly the `expected` broken rules turns up."""
    pool = list(players.values())
    for _ in range(tries):
        ids = []
        for role, count in shape.items():
            ids += pick(pool, role, count)
        rng.shuffle(ids)
        team = build(players, ids, name, owner)
        if broken_rule_names(team) == expected:
            return team
    raise RuntimeError(f"could not build {name} breaking {expected}")


def stacked(players, name, owner):
    """8 players from one franchise (over the 7 limit), roles and budget kept legal."""
    pool = list(players.values())
    for _ in range(20000):
        franchise = rng.choice(FRANCHISES)[1]
        home = [p for p in pool if p.franchise == franchise]
        away = [p for p in pool if p.franchise != franchise]
        ids = (
            [p.player_id for p in rng.sample([p for p in home if p.role == "WK"], 1)]
            + [p.player_id for p in rng.sample([p for p in home if p.role == "BAT"], 3)]
            + [p.player_id for p in rng.sample([p for p in home if p.role == "AR"], 1)]
            + [p.player_id for p in rng.sample([p for p in home if p.role == "BOWL"], 3)]
            + [p.player_id for p in rng.sample([p for p in away if p.role == "BAT"], 1)]
            + [p.player_id for p in rng.sample([p for p in away if p.role == "AR"], 1)]
            + [p.player_id for p in rng.sample([p for p in away if p.role == "BOWL"], 1)]
        )
        rng.shuffle(ids)
        team = build(players, ids, name, owner)
        if broken_rule_names(team) == {"franchise_limit"}:
            return team
    raise RuntimeError("could not build stacked team")


def over_budget(players, name, owner):
    """Legal roles and franchises but too expensive: choose from the priciest players."""
    pool = sorted(players.values(), key=lambda p: -p.credits)
    for _ in range(20000):
        ids = []
        for role, count in {"WK": 1, "BAT": 4, "AR": 2, "BOWL": 4}.items():
            top = [p for p in pool if p.role == role][:15]
            ids += [p.player_id for p in rng.sample(top, count)]
        rng.shuffle(ids)
        team = build(players, ids, name, owner)
        if broken_rule_names(team) == {"budget"}:
            return team
    raise RuntimeError("could not build over-budget team")


def duplicate_player(players, name, owner):
    """A legal team where one BAT is listed twice (replacing another BAT, so role counts stay legal)."""
    for _ in range(20000):
        legal = attempt(players, {"WK": 1, "BAT": 4, "AR": 2, "BOWL": 4}, name, owner, set())
        ids = [p.player_id for p in legal.players]
        bats = [i for i, p in enumerate(legal.players) if p.role == "BAT"]
        ids[bats[1]] = ids[bats[0]]
        team = build(players, ids, name, owner)
        if broken_rule_names(team) == {"duplicate_players"}:
            return team
    raise RuntimeError("could not build duplicate-player team")


def write_teams(teams, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump([t.to_dict() for t in teams], f, indent=2)


def make_teams(players):
    legal_shape = {"WK": 1, "BAT": 4, "AR": 2, "BOWL": 4}
    good = [
        attempt(players, legal_shape, "Lahore Lions", "Ayesha", set()),
        attempt(players, {"WK": 1, "BAT": 3, "AR": 3, "BOWL": 4}, "Model Town XI", "Bilal", set()),
        attempt(players, {"WK": 2, "BAT": 4, "AR": 1, "BOWL": 4}, "Gulberg Giants", "Chaudhry", set()),
    ]
    write_teams(good, DATA / "good_teams.json")

    # two invented illegal teams that break DIFFERENT rules (Deliverable 2)
    over_the_moon = over_budget(players, "Over The Moon", "Zara")
    no_keeper = attempt(players, {"BAT": 5, "AR": 2, "BOWL": 4}, "No Keeper XI", "Hamza", {"roles"})
    write_teams([over_the_moon, no_keeper], DATA / "bad_teams.json")

    # sample_teams.csv: 2 legal + 4 illegal, with the reason noted in the name
    sample = [
        good[0],
        good[1],
        over_the_moon,
        stacked(players, "Stack United", "Imran"),
        no_keeper,
        duplicate_player(players, "Twin Towers", "Sana"),
    ]
    with open(DATA / "sample_teams.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["team_name", "owner", "player_ids", "captain_id", "vice_captain_id"])
        for t in sample:
            d = t.to_dict()
            writer.writerow([d["team_name"], d["owner"], ";".join(d["player_ids"]), d["captain_id"], d["vice_captain_id"]])


# --- matches (Cricsheet-shaped, synthetic) -------------------------------------------------


def make_match(number, players, home, away):
    by_franchise = {}
    for p in players.values():
        by_franchise.setdefault(p.franchise, []).append(p)

    def lineup(franchise):
        squad = by_franchise[franchise]
        order = [p for p in squad if p.role in ("WK", "BAT")][:6] + [p for p in squad if p.role == "AR"][:2]
        order += [p for p in squad if p.role == "BOWL"][:3]
        return order

    innings = []
    for bat_fr, bowl_fr in ((home, away), (away, home)):
        batters = [p.name for p in lineup(bat_fr)]
        bowlers = [p.name for p in by_franchise[bowl_fr] if p.role in ("BOWL", "AR")][:5]
        striker, non_striker, next_in, wickets = 0, 1, 2, 0
        overs = []
        for over_no in range(20):
            bowler = bowlers[over_no % 5]
            balls, legal = [], 0
            while legal < 6:
                roll = rng.random()
                delivery = {
                    "batter": batters[striker],
                    "bowler": bowler,
                    "non_striker": batters[non_striker],
                }
                if roll < 0.04:  # wide: extra ball, no run off the bat
                    delivery["runs"] = {"batter": 0, "extras": 1, "total": 1}
                    delivery["extras"] = {"wides": 1}
                    balls.append(delivery)
                    continue
                if roll < 0.06:  # no-ball: extra ball, bat can still score
                    off_bat = rng.choice([0, 1, 4])
                    delivery["runs"] = {"batter": off_bat, "extras": 1, "total": off_bat + 1}
                    delivery["extras"] = {"noballs": 1}
                    balls.append(delivery)
                    continue
                off_bat = rng.choices([0, 1, 2, 3, 4, 6], weights=[34, 34, 8, 1, 14, 9])[0]
                delivery["runs"] = {"batter": off_bat, "extras": 0, "total": off_bat}
                if rng.random() < 0.04 and wickets < 10 and next_in < len(batters):
                    delivery["wickets"] = [{"player_out": batters[striker], "kind": "caught"}]
                    wickets += 1
                    striker = next_in
                    next_in += 1
                elif off_bat % 2 == 1:
                    striker, non_striker = non_striker, striker
                balls.append(delivery)
                legal += 1
            striker, non_striker = non_striker, striker  # end of over
            overs.append({"over": over_no, "deliveries": balls})
        innings.append({"team": bat_fr, "overs": overs})
    return {
        "meta": {"data_version": "synthetic-placeholder", "match_number": number},
        "info": {"match_number": number, "teams": [home, away], "overs": 20},
        "innings": innings,
    }


def make_matches(players):
    pairs = [(0, 1), (2, 3), (4, 5), (6, 7)]
    for number, (a, b) in enumerate(pairs, start=1):
        match = make_match(number, players, FRANCHISES[a][1], FRANCHISES[b][1])
        with open(DATA / "matches" / f"match_{number}.json", "w", encoding="utf-8") as f:
            json.dump(match, f, indent=1)


if __name__ == "__main__":
    (DATA / "matches").mkdir(parents=True, exist_ok=True)
    make_players()
    pool = load_players(DATA / "players.csv")
    make_teams(pool)
    make_matches(pool)
    print(f"wrote {len(pool)} players, teams and 4 matches to {DATA}")
