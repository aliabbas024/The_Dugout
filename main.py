"""Dugout from the command line: Deliverables 1 and 2 (Sessions 3 to 6).

    python main.py                        the whole report, using data/my_team.csv
    python main.py data/my_team.csv       the same, with the team file named
    python main.py --reverse              league table most expensive first

It prints, in order:
    1. the player pool, by franchise and by role
    2. every team in data/sample_teams.csv with LEGAL or its problems, then a summary
    3. my own XI (B3) with the credits left and its verdict
    4. the league table (B4): every team, cheapest first
    5. the six teams in bad_teams.csv and bad_teams.json, each refused without a crash

The other entry points: python match_report.py (a match scorecard), python -m ali_dugout.main
(the older demo), and the Week 3 scripts listed in the README.
"""

import argparse

from ali_dugout.errors import DataLoadError, InvalidTeamError, PlayerNotFoundError
from ali_dugout.loader import (
    DATA_DIR,
    load_players,
    load_team,
    load_teams,
    read_team_entries,
    read_team_rows,
    team_from_row,
)
from ali_dugout.models import FantasyTeam, League


def show_pool(players):
    """How many players there are per franchise and per role."""
    by_franchise = {}
    by_role = {}
    for player in players.values():
        by_franchise[player.franchise] = by_franchise.get(player.franchise, 0) + 1
        by_role[player.role] = by_role.get(player.role, 0) + 1

    print(f"Player pool: {len(players)} players")
    print("Players by franchise:")
    for franchise in sorted(by_franchise):
        print(f"  {franchise}: {by_franchise[franchise]}")
    print("Players by role:")
    for role in sorted(by_role):
        print(f"  {role}: {by_role[role]}")


def show_team(team):
    """A team's players, cost and captains."""
    print(f"\nTeam {team.team_name} by {team.owner}:")
    for player in team.players:
        print(f"  {player}")
    print(f"Total credits: {team.total_credits()}")
    captain = team.captain.name if team.captain else "none"
    vice = team.vice_captain.name if team.vice_captain else "none"
    print(f"Captain: {captain}, Vice-captain: {vice}")


def show_verdict(team):
    """LEGAL, or ILLEGAL and every problem. Returns True for a legal team."""
    problems = team.check_rules()
    if not problems:
        print("LEGAL")
        return True
    print("ILLEGAL:")
    for problem in problems:
        print(f"  - {problem}")
    return False


def check_sample_teams(teams):
    """Session 4: every sample team, then a summary line."""
    legal = []
    illegal = []
    for team in teams:
        show_team(team)
        (legal if show_verdict(team) else illegal).append(team)

    print(f"\nSummary: {len(legal)} legal, {len(illegal)} illegal out of {len(teams)} teams")
    print("Legal teams:")
    for team in legal:
        print(f"  {team.team_name}")
    print("Illegal teams:")
    for team in illegal:
        print(f"  {team.team_name}")


def show_my_team(team):
    """Deliverable 1, B3: my XI, the credits left, and its verdict."""
    print("\n=== My team ===")
    show_team(team)
    print(f"Credits left: {team.remaining_credits()}")
    show_verdict(team)


def show_league_table(league, reverse=False):
    """Deliverable 1, B4: one line per team, cheapest first (or most expensive first)."""
    order = "most expensive first" if reverse else "cheapest first"
    print(f"\n=== {league.name}: league table, {order} ===")
    for team in league.rank_teams(reverse=reverse):
        verdict = "ILLEGAL" if team.check_rules() else "LEGAL"
        print(f"{team.team_name:<18}{team.owner:<10}{team.total_credits():>7}   {verdict}")


# --- Session 5: refusing illegal teams without crashing -----------------------------------------


def report(team_name, problems):
    """Print one verdict. An empty list of problems means the team is legal."""
    if not problems:
        print(f"  {team_name}: LEGAL")
        return
    print(f"  {team_name}: REJECTED")
    for problem in problems:
        print(f"    - {problem}")


def report_on_row(row, players):
    """Build one team from a CSV row and say whether it is legal. True if it was refused."""
    try:
        team = team_from_row(row, players)
        team.validate()
    except PlayerNotFoundError as error:
        report(row["team_name"], [str(error)])
    except InvalidTeamError as error:
        report(error.team_name, error.problems)
    else:
        report(team.team_name, [])
        return False
    return True


def report_on_entry(entry, players):
    """The same check as report_on_row, for a team that arrived as JSON (Session 6)."""
    try:
        team = FantasyTeam.from_dict(entry, players)
        team.validate()
    except PlayerNotFoundError as error:
        report(entry["team_name"], [str(error)])
    except InvalidTeamError as error:
        report(error.team_name, error.problems)
    else:
        report(team.team_name, [])
        return False
    return True


def check_bad_teams(players):
    """The six teams the league office could not accept, in both formats."""
    print("\n=== The six teams the league office could not accept (bad_teams.csv) ===")
    rows = read_team_rows(DATA_DIR / "bad_teams.csv")
    refused = sum(report_on_row(row, players) for row in rows)
    print(f"{refused} of {len(rows)} teams refused")

    print("\n=== The same six teams, as they arrive over the API (bad_teams.json) ===")
    entries = read_team_entries(DATA_DIR / "bad_teams.json")
    refused = sum(report_on_entry(entry, players) for entry in entries)
    print(f"{refused} of {len(entries)} teams refused")
    print("\nDone. The program did not crash.")


def main():
    parser = argparse.ArgumentParser(description="Dugout: player pool, team rules and league table")
    parser.add_argument("team_file", nargs="?", default=str(DATA_DIR / "my_team.csv"),
                        help="my team, as a teams CSV file (default data/my_team.csv)")
    parser.add_argument("--reverse", action="store_true",
                        help="print the league table most expensive first")
    args = parser.parse_args()

    try:
        players = load_players(DATA_DIR / "players.csv")
        show_pool(players)

        print("\n=== Sample teams (data/sample_teams.csv) ===")
        sample_teams = load_teams(DATA_DIR / "sample_teams.csv", players)
        check_sample_teams(sample_teams)

        my_team = load_team(args.team_file, players)
        if my_team is None:
            print(f"\n{args.team_file} holds no team")
        else:
            show_my_team(my_team)

        league = League("Dugout League")
        for team in sample_teams + ([my_team] if my_team else []):
            league.add_team(team)
        show_league_table(league, reverse=args.reverse)

        check_bad_teams(players)
    except (DataLoadError, PlayerNotFoundError) as error:
        print(f"Error: {error}")
        raise SystemExit(1)


# Only run when this file is executed directly, not when it is imported.
if __name__ == "__main__":
    main()
