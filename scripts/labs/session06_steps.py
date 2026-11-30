"""Lab 6 (Week 2, Session 6): the match steps, Your turn 3, and Try it yourself.

    python scripts/labs/session06_steps.py

Week 2 had four matches; the Week 3 pack has twelve. The lab's questions are asked about
matches 1 to 4, as in the lab. Nothing is written into data/: the save-and-load check
uses a temporary folder.
"""

import json
import tempfile
from pathlib import Path

import _path  # noqa: F401

from ali_dugout.loader import (
    DATA_DIR,
    load_players,
    load_team,
    load_teams,
    load_teams_json,
    read_team_entries,
    save_teams_json,
)
from ali_dugout.matches import (
    batter_card,
    batter_runs,
    bowler_card,
    count_deliveries,
    dot_balls,
    load_match,
    match_path,
    most_expensive_over,
    top_scorers,
    wides,
)

WEEK2_MATCHES = range(1, 5)


def steps_1_to_3():
    match = load_match(match_path(1))
    print("Steps 1 to 3 on match 1")
    print(f"  keys: {list(match.keys())}")
    print(f"  {match['info']['teams']} at {match['info']['venue']}")
    print(f"  {len(match['innings'])} innings, {len(match['innings'][0]['overs'])} overs in the first")
    print(f"  {count_deliveries(match)} deliveries in the match")
    print(f"  Fakhar Zaman: {batter_runs(match, 'Fakhar Zaman')} runs, {batter_card(match, 'Fakhar Zaman')}")


def captain_runs(players):
    """Your turn 3: my captain's and vice-captain's runs in each match."""
    team = load_team(DATA_DIR / "my_team.csv", players)
    print("\nYour turn 3: my captain and vice-captain, matches 1 to 4")
    totals = {team.captain.name: 0, team.vice_captain.name: 0}
    for number in WEEK2_MATCHES:
        match = load_match(match_path(number))
        line = []
        for name in totals:
            runs = batter_runs(match, name)
            totals[name] += runs
            line.append(f"{name} {runs}")
        print(f"  match {number}: " + ", ".join(line))
    best = max(totals, key=totals.get)
    verdict = "the right choice" if best == team.captain.name else "the wrong way round"
    print(f"  totals: {totals}. On runs alone, {best} scores more: my captaincy is {verdict}.")


def try_it_yourself(players):
    matches = {number: load_match(match_path(number)) for number in WEEK2_MATCHES}

    print("\n1. The three leading scorers of each match, and the most runs across all four")
    overall = {}
    for number, match in matches.items():
        leaders = top_scorers(match, 3)
        print(f"  match {number}: " + ", ".join(f"{name} {runs}" for name, runs in leaders))
        for name, runs in top_scorers(match, 1000):
            overall[name] = overall.get(name, 0) + runs
    name = max(overall, key=overall.get)
    print(f"  most runs in matches 1-4: {name}, {overall[name]}")

    print("\n2. bowler_card: Shaheen Shah Afridi in match 1")
    print(f"  {bowler_card(matches[1], 'Shaheen Shah Afridi')}")

    print("\n3. Match 1: dot balls and wides")
    print(f"  {dot_balls(matches[1])} dot balls, {wides(matches[1])} wides")

    print("\n4. The most expensive over of the four matches")
    worst = max((most_expensive_over(m) + (n,) for n, m in matches.items()), key=lambda r: r[0])
    runs, team, over, bowler, number = worst
    print(f"  {runs} runs: match {number}, {team} batting, over {over}, bowled by {bowler}")

    print("\n5. Save all the sample teams to one JSON file and load them back")
    teams = load_teams(DATA_DIR / "sample_teams.csv", players)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "teams.json"
        save_teams_json(path, teams)
        again = load_teams_json(path, players)
        same = all(a.total_credits() == b.total_credits() and a.to_dict() == b.to_dict()
                   for a, b in zip(teams, again))
        print(f"  {len(again)} teams back, every total matches: {same}")
        print("  the first one, as saved:")
        print("  " + json.dumps(read_team_entries(path)[0])[:110] + " ...")


def main():
    players = load_players(DATA_DIR / "players.csv")
    steps_1_to_3()
    captain_runs(players)
    try_it_yourself(players)


if __name__ == "__main__":
    main()
