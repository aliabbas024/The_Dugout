"""The first twelve matches, for tests that check published numbers.

The course's reference numbers (leaderboard_after_match12.csv and the class totals in
the brief) cover exactly matches 1-12. Loading those twelve by name keeps these tests
true after the final, match 13, is dropped into data/matches/.
"""

from dugout.matches import load_match, match_path


def season_after_match12():
    return [load_match(match_path(number)) for number in range(1, 13)]
