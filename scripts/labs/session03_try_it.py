"""Lab 3 (Week 1, Session 3), Try it yourself.

    python scripts/labs/session03_try_it.py
"""

import _path  # noqa: F401  (puts the repo on sys.path)

from ali_dugout.errors import PlayerNotFoundError
from ali_dugout.loader import DATA_DIR, load_players, team_from_row
from ali_dugout.services import cheapest, most_expensive


def main():
    players = load_players(DATA_DIR / "players.csv")

    print("1. The cheapest player of each role")
    for role in ("WK", "BAT", "AR", "BOWL"):
        print(f"   {role:<4} {cheapest(players, role)}")

    print("\n2. The five most expensive players")
    for player in most_expensive(players, 5):
        print(f"   {player}")

    print("\n3. One id in my team changed to P999")
    row = {"team_name": "Ali XI", "owner": "Ali", "captain": "P027", "vice_captain": "P072",
           "players": "P027;P072;P056;P091;P108;P054;P042;P065;P066;P045;P999"}
    try:
        team_from_row(row, players)
    except PlayerNotFoundError as error:
        # In Week 1 this was a bare KeyError: 'P999'. Week 2 gave it a name and a sentence.
        print(f"   {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()
