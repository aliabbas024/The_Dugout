"""Lab 4 (Week 1, Session 4), Try it yourself.

    python scripts/labs/session04_try_it.py
"""

import _path  # noqa: F401

from ali_dugout import rules
from ali_dugout.loader import DATA_DIR, load_players, load_teams
from ali_dugout.models import League


def main():
    players = load_players(DATA_DIR / "players.csv")
    teams = load_teams(DATA_DIR / "sample_teams.csv", players)

    print("1. Which sample teams pick the same player twice?")
    for team in teams:
        for problem in rules.check_no_duplicates(team):
            print(f"   {team.team_name}: {problem}")
    print("   (Only Double Booked, the test team I added for it. The six class teams have none.)")

    league = League("Dugout League")
    for team in teams:
        league.add_team(team)

    print("\n2. The league from most to least expensive")
    for team in league.rank_teams(reverse=True):
        print(f"   {team.team_name:<18}{team.total_credits():>7}")

    print("\n3. With MAX_CREDITS at 95, which teams become illegal?")
    legal_at_100 = {team.team_name for team in league.legal_teams()}
    original = rules.MAX_CREDITS
    rules.MAX_CREDITS = 95          # only for this experiment, never in the real rules
    try:
        legal_at_95 = {team.team_name for team in league.legal_teams()}
    finally:
        rules.MAX_CREDITS = original
    for name in sorted(legal_at_100 - legal_at_95):
        print(f"   {name}")


if __name__ == "__main__":
    main()
