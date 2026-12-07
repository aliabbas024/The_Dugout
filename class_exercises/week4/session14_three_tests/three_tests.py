"""Lab 14 exercise: three tests 'written by an AI' for the Dugout scorer.

The course's own teaching-demos/session-14/three_tests.py was not in the Week 4
files, so this is my version of the same exercise, with the same three cases:

    one passes and is right,
    one fails, and reading it shows the TEST is wrong, not my code,
    one passes and is wrong: it can never fail, whatever you break.

Run it from the repository root (the file name does not start with test_, so a
plain `pytest -q tests` never picks it up by accident):

    pytest class_exercises/week4/session14_three_tests/three_tests.py -v

The answers are in ANSWERS.md next to this file.
"""

import numpy as np

from dugout.points import RUNS_BONUS, batting_points, highest_bonus


def card(runs, dismissed=False):
    return {"runs_off_bat": np.array(runs), "legal_ball": np.ones(len(runs)), "dismissed": dismissed}


def test_a_fifty_earns_sixteen():
    # Rule: highest milestone bonus only.
    assert highest_bonus(50, RUNS_BONUS) == 16


def test_a_fifty_is_worth_seventy_four():
    # Rule: "a fifty earns the 50 bonus and the 30 bonus".
    assert batting_points(card([1] * 50), "BAT") == 50 + 16 + 8


def test_batting_points_are_a_number():
    # Rule: batting points are worked out for every innings.
    points = batting_points(card([4, 6, 1]), "BAT")
    try:
        assert points >= 0
    except AssertionError:
        pass
    assert isinstance(points, (int, float, np.integer, np.floating))
