"""Score your own team with whatever you have written so far.

    python score.py                                  your team and the class, every released match
    python score.py data/matches/match_13.json       points for every player in one match (Session 16)

GIVEN TO YOU, extended in Week 4 for the final: it now reads every match file in
data/matches (so match_13 counts as soon as it is dropped in) and takes an optional
match file to score on its own. Not part of the deliverable. It calls your functions and prints
what comes back, so that you can watch your own team's season appear as the
engine comes alive. Early on it will say that functions are missing. That is
the point: run it again after every two or three.
"""

from dugout.errors import PlayerNotFoundError
from dugout.loader import load_players, load_team, load_teams
import sys

from dugout.matches import load_match, released_match_paths
from dugout.tally import player_roles
import dugout.points as points



def main():
    players = load_players("data/players.csv")
    roles = player_roles(players)
    try:
        my_team = load_team("data/my_team.csv", players)
    except PlayerNotFoundError as error:
        print()
        print(f"data/my_team.csv does not hold a real team yet: {error}")
        print("Put your own eleven player ids in that file, the way you did in Week 1,")
        print("and run this again. The class leaderboard below still works.")
        my_team = None

    print()
    if len(sys.argv) > 1:
        show_match(sys.argv[1], my_team, roles)
        return

    paths = released_match_paths()
    season = [load_match(path) for path in paths]

    if my_team is not None:
        print(f"{my_team.team_name}, owned by {my_team.owner}")
        print(f"Captain {my_team.captain.name}, vice-captain {my_team.vice_captain.name}")
        print()
        show_team(my_team, season, roles, paths)

    show_class(players, season, roles)


def show_team(my_team, season, roles, paths):
    """Print one team's season, match by match, then the last match in detail."""

    scored = points.team_season_points(my_team, season, roles)
    if scored is None:
        print("team_season_points() is not written yet, so there is nothing to show.")
        print("Run python check_points.py to see which functions are done.")
        return

    print("Match by match:")
    for path, got in zip(paths, scored["per_match"]):
        bar = "#" * max(0, int(got / 10))
        print(f"  {path.stem:>8}  {got:8.1f}  {bar}")
    print(f"  {'total':>8}  {scored['total']:8.1f}")
    print()

    latest = points.team_match_points(my_team, season[-1], roles)
    if latest:
        print("Who did what in the last match:")
        ranked = sorted(latest["players"], key=lambda row: -row["points"])
        for row in ranked:
            flag = ""
            if row["multiplier"] == 2.0:
                flag = "  (C)"
            elif row["multiplier"] == 1.5:
                flag = "  (VC)"
            print(f"  {row['name']:<24} {row['base']:5}  x{row['multiplier']}  "
                  f"= {row['points']:7.1f}{flag}")
        print()


def show_match(path, my_team, roles):
    """Print every player's points in one match, best first, then my team's total in it."""

    match = load_match(path)
    scored = points.score_match(match, roles)
    print(f"{path}: points for every player in the match")
    ranked = sorted(scored.items(), key=lambda item: -item[1]["total"])
    for name, card in ranked:
        print(f"  {name:<24} {card['role']:<4}  bat {card['batting']:4}  "
              f"bowl {card['bowling']:4}  field {card['fielding']:3}  = {card['total']:4}")
    if my_team is not None:
        mine = points.team_match_points(my_team, match, roles)
        print()
        print(f"{my_team.team_name} in this match: {mine['total']:.1f}")
    print()


def show_class(players, season, roles):
    """Print the whole class, ranked."""

    teams = load_teams("data/class_teams.csv", players)
    rows = []
    for team in teams:
        got = points.team_season_points(team, season, roles)
        if got is None:
            return
        rows.append((got["total"], team.owner, team.team_name))

    print("The class, after the matches released so far:")
    for place, (total, owner, name) in enumerate(sorted(rows, reverse=True), 1):
        print(f"  {place}. {owner:<10} {name:<18} {total:8.1f}")
    print()


if __name__ == "__main__":
    main()
