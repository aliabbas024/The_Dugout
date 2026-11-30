"""Command-line demo of everything built in sessions 1-4 and Deliverable 1.

    python -m ali_dugout.main
    python -m ali_dugout.main --reverse          # league table most expensive first
    python -m ali_dugout.main --match 7 --batter "Sahibzada Farhan"

Week 3 has its own entry points: python -m ali_dugout.season, python -m ali_dugout.report,
python score.py, python check_points.py and python check_report.py.
"""

import argparse

from . import matches, services
from .errors import DugoutError
from .loader import DATA_DIR, load_players, load_teams_csv


def show_team(team):
    print(team)
    print("Roles:", team.count_by_role())
    print("Captain:", team.captain)
    print("Vice-captain:", team.vice_captain)


def show_rule_report(teams):
    print("\n=== Rule check on sample_teams.csv ===")
    for team in teams:
        problems = team.check_rules()
        if problems:
            print(f"ILLEGAL  {team.team_name}")
            for problem in problems:
                print(f"           - {problem}")
        else:
            print(f"LEGAL    {team.team_name} ({team.total_credits()} credits)")


def show_league_table(teams, reverse):
    order = "most expensive first" if reverse else "cheapest first"
    print(f"\n=== League table by cost ({order}) ===")
    print(f"{'Team':<18}{'Owner':<12}{'Cost':>7}{'Left':>7}")
    for team in services.league_table(teams, reverse=reverse):
        print(f"{team.team_name:<18}{team.owner:<12}{team.total_credits():>7}{team.remaining_credits():>7}")


def show_match(number, batter):
    match = matches.load_match(matches.match_path(number))
    print(f"\n=== Match {number}: {' vs '.join(match['info']['teams'])} ===")
    total = matches.count_deliveries(match)
    print(f"Deliveries bowled: {total} ({matches.extra_deliveries(match)} extra: wides/no-balls)")
    if batter:
        print(matches.batter_card(match, batter))


def main():
    parser = argparse.ArgumentParser(description="Dugout fantasy league demo")
    parser.add_argument("--reverse", action="store_true", help="sort the league table most expensive first")
    parser.add_argument("--match", type=int, default=1, help="match number to summarise (1-12)")
    parser.add_argument("--batter", help="print a batting card for this batter in --match")
    args = parser.parse_args()

    try:
        players = load_players()
        print(f"Loaded {len(players)} players")
        teams = load_teams_csv(DATA_DIR / "sample_teams.csv", players)

        print("\n=== First team ===")
        show_team(teams[0])
        show_rule_report(teams)
        show_league_table(teams, args.reverse)
        show_match(args.match, args.batter)
    except DugoutError as err:
        print(f"Error: {err}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
