"""Read one real match file and print what happened in it (Session 6).

    python match_report.py                               match 1
    python match_report.py data/matches/match_03.json    any match file
    python match_report.py 7                             match 7, by number
"""

import sys

from ali_dugout.errors import DataLoadError
from ali_dugout.matches import (
    batter_card,
    innings_runs,
    load_match,
    match_path,
    match_summary,
    top_scorers,
)


def path_from_args(args):
    """A file path, a match number, or match 1 when nothing was typed."""
    if not args:
        return match_path(1)
    if args[0].isdigit():
        return match_path(int(args[0]))
    return args[0]


def print_report(match):
    summary = match_summary(match)
    home, away = summary["teams"]

    print(f"{home} v {away}")
    print(f"{summary['date']}, {summary['venue']}")
    for team, runs in innings_runs(match).items():
        print(f"  {team}: {runs}")
    print(f"Winner: {summary['winner']} {summary['margin']}".rstrip())

    print("\nLeading scorers")
    for name, _runs in top_scorers(match, 3):
        card = batter_card(match, name)
        print(
            f"  {name:22s} {card['runs']:3d} off {card['balls']:3d} balls"
            f"   4s: {card['fours']:2d}   6s: {card['sixes']:2d}"
        )


def main():
    path = path_from_args(sys.argv[1:])
    try:
        match = load_match(path)
    except DataLoadError as error:   # a missing file, or a file that is not valid JSON
        print(error)
        return
    print_report(match)


if __name__ == "__main__":
    main()
