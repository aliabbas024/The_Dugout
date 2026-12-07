"""Lab 14: four milestone tests for batting_points, written with an AI (see AI_NOTES.md).

The five-part prompt for them is in class_exercises/week4/prompts.md. They go
through batting_points itself, not highest_bonus, so they check that the bonus
is actually added to the runs.

Checked with the four questions: they run; every name exists in dugout.points;
the numbers match the rules sheet (highest bonus only, so a fifty is 50 + 16 =
66, never 50 + 16 + 8 = 74); and they fail when the fifty bonus is broken
(check_tests.py). Every innings is made of singles, so no four or six bonus
is mixed into the numbers.
"""

from dugout.points import batting_points


def test_twenty_nine_singles_score_twenty_nine(make_card):
    # Rule: the milestone bonus starts at 30, so 29 runs earn only the runs.
    assert batting_points(make_card([1] * 29), "BAT") == 29


def test_thirty_singles_score_thirty_eight(make_card):
    # Rule: 30 runs earn +8.
    assert batting_points(make_card([1] * 30), "BAT") == 38


def test_fifty_singles_score_sixty_six(make_card):
    # Rule: highest bonus only. A fifty earns +16, not +16 and +8.
    assert batting_points(make_card([1] * 50), "BAT") == 66


def test_hundred_singles_score_one_hundred_and_thirty_two(make_card):
    # Rule: highest bonus only. A hundred earns +32 and nothing else.
    assert batting_points(make_card([1] * 100), "BAT") == 132
