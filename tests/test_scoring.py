"""Tests for the scoring rules.

One rule, one test. The rules sheet is already the list: read a line of it,
write the test that would catch someone ignoring it, move to the next line.

Three fixtures are available to any test here, from conftest.py:

    players      the whole pool, as a dict of id -> Player
    legal_team   the team in data/my_team.csv, which breaks no rules
    make_card    a function that builds a tally card by hand, so you do not
                 need a match file:

                     innings = make_card([4, 6])                # two balls
                     duck    = make_card([0, 0], dismissed=True)
                     spell   = make_card([], wickets_credited=3)

Sessions 13 and 14.
"""

from dugout.points import (
    RUNS_BONUS,
    batting_points,
    bowling_points,
    fielding_points,
    highest_bonus,
    multiplier_for,
)


def test_fifty_earns_sixteen_and_not_twenty_four():
    """Rules sheet: the highest milestone bonus only, never two added together.

    Assert that highest_bonus(50, RUNS_BONUS) is 16.
    """
    assert highest_bonus(50, RUNS_BONUS) == 16


def test_twenty_nine_earns_nothing():
    """The bonus starts at 30, so 29 is just 29 runs and no bonus."""
    assert highest_bonus(29, RUNS_BONUS) == 0


def test_a_thirty_is_eight_and_a_hundred_is_thirty_two():
    """Both ends of the bonus table, in one test."""
    assert highest_bonus(30, RUNS_BONUS) == 8
    assert highest_bonus(100, RUNS_BONUS) == 32


def test_duck_costs_a_batter_two(make_card):
    """A duck is: out, for 0, having faced at least one ball. It costs 2.

    Build the card with dismissed=True, then assert batting_points is -2.
    """
    duck = make_card([0, 0, 0], dismissed=True)
    assert batting_points(duck, "BAT") == -2


def test_duck_is_free_for_a_bowler(make_card):
    """The same innings, role BOWL. The rules sheet exempts bowlers."""
    duck = make_card([0, 0, 0], dismissed=True)
    assert batting_points(duck, "BOWL") == 0


def test_not_out_for_zero_is_not_a_duck(make_card):
    """No dismissal, no penalty. Nought not out costs nothing."""
    not_out = make_card([0, 0, 0], dismissed=False)
    assert batting_points(not_out, "BAT") == 0


def test_boundaries_pay_on_top_of_the_runs(make_card):
    """A four and a six: 10 runs, +1 for the four, +2 for the six.

    Worked out by hand first: 10 + 1 + 2 = 13, and 10 runs is below the
    30 bonus, so nothing else is added.
    """
    innings = make_card([4, 6])
    assert batting_points(innings, "BAT") == 13


def test_run_out_is_not_the_bowlers_wicket(make_card):
    """A run out is worth 0 to the bowler and 6 to the fielder who made it.

    Build a card with run_outs=1 and wickets_credited=0, then assert on
    both bowling_points and fielding_points.
    """
    card = make_card([], run_outs=1, wickets_credited=0)
    assert bowling_points(card) == 0
    assert fielding_points(card) == 6


def test_captain_doubles_and_vice_captain_adds_half(legal_team):
    """Captain x2, vice-captain x1.5, everyone else x1.

    multiplier_for(player, team) is the function under test. Check all three
    cases, including a player who is neither.
    """
    captain = legal_team.captain
    vice = legal_team.vice_captain
    neither = next(
        p for p in legal_team.players
        if p.player_id not in (captain.player_id, vice.player_id)
    )
    assert multiplier_for(captain, legal_team) == 2.0
    assert multiplier_for(vice, legal_team) == 1.5
    assert multiplier_for(neither, legal_team) == 1.0
