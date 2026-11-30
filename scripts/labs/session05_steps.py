"""Lab 5 (Week 2, Session 5): the four steps, then Try it yourself.

    python scripts/labs/session05_steps.py

Steps 1 to 4 are the lab's step1.py ... step3.py and report_on_row, in one file. Step 1
raises on purpose, so it is caught here and printed instead of stopping the script.
"""

import _path  # noqa: F401

from ali_dugout.errors import DugoutError, InvalidTeamError, PlayerNotFoundError
from ali_dugout.loader import DATA_DIR, load_players, load_teams, read_team_rows, team_from_row
from ali_dugout.models import find_player
from ali_dugout.services import find_player as forgiving_find_player


def step1():
    print("Step 1: my own error, with a name and a sentence")
    try:
        raise PlayerNotFoundError("P999")
    except PlayerNotFoundError as error:
        print(f"  {type(error).__module__}.{type(error).__name__}: {error}")


def step2(players):
    print("\nStep 2: find_player instead of KeyError")
    print(f"  {find_player(players, 'P089')}")
    try:
        find_player(players, "P999")
    except PlayerNotFoundError as error:
        print(f"  {error} (error.player_id = {error.player_id})")


def step3(players):
    print("\nStep 3: validate() refuses four of the six sample teams")
    for team in load_teams(DATA_DIR / "sample_teams.csv", players)[:6]:
        try:
            team.validate()
            print(f"  {team.team_name}: LEGAL")
        except InvalidTeamError as error:
            print(f"  {team.team_name}: {error}")


def report_on_row(row, players):
    """Try it yourself 1, 3 and 5: catch the parent class, add a finally, count refusals.

    Catching DugoutError makes the code shorter, but loses the difference between a bad
    id and a broken rule: both now print the same way, and error.problems is gone for one
    of them. It also catches DataLoadError, which this function did not mean to handle.
    """
    try:
        team = team_from_row(row, players)
        team.validate()
    except DugoutError as error:
        # Try it yourself 2: one problem only, for a one-line summary
        summary = error.worst_problem() if isinstance(error, InvalidTeamError) else str(error)
        print(f"  {row['team_name']}: REJECTED ({summary})")
        return True
    else:
        print(f"  {team.team_name}: LEGAL")
        return False
    finally:
        # Runs every time, refused or not. Useful for a log line or closing a connection,
        # not for the verdict itself.
        print(f"    (checked {row['team_name']})")


def step4_and_try_it(players):
    print("\nStep 4 and Try it yourself: bad_teams.csv, one line per team")
    rows = read_team_rows(DATA_DIR / "bad_teams.csv")
    refused = sum(report_on_row(row, players) for row in rows)
    print(f"  {refused} of {len(rows)} teams refused")


def forgiving_ids(players):
    print("\nTry it yourself 4: should an id be forgiving about case?")
    print(f"  forgiving lookup of 'p089': {forgiving_find_player(players, 'p089').name}")
    try:
        find_player(players, "p089")
    except PlayerNotFoundError as error:
        print(f"  strict lookup of 'p089': {error}")
    print("  My API is forgiving for GET /players/{id}, where a wrong guess costs nothing,")
    print("  and strict for team registration, where a saved file should hold the real id.")


def main():
    players = load_players(DATA_DIR / "players.csv")
    step1()
    step2(players)
    step3(players)
    step4_and_try_it(players)
    forgiving_ids(players)


if __name__ == "__main__":
    main()
