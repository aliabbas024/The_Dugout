"""Tests for the rules that decide whether a team may play.

Two fixtures do the setup:

    legal_team             the team in data/my_team.csv, which passes
    franchise_heavy_team   the same team with eight Karachi Kings players
                           swapped in, so it breaks the franchise rule and
                           nothing else

Some of these need pytest.raises, because the correct behaviour is a refusal.

Session 13.
"""

import pytest

from dugout.errors import InvalidTeamError, PlayerNotFoundError
from dugout.models import find_player


def test_a_legal_team_passes(legal_team):
    """check_rules() on a legal team returns an empty list."""
    assert legal_team.check_rules() == []


def test_legal_team_validates_without_raising(legal_team):
    """validate() on a legal team raises nothing at all.

    There is no assert in this one. Calling it and not crashing is the test.
    """
    legal_team.validate()


def test_eight_from_one_franchise_is_refused(franchise_heavy_team):
    """Rules sheet: at most 7 players from a single franchise."""
    with pytest.raises(InvalidTeamError):
        franchise_heavy_team.validate()


def test_the_franchise_team_breaks_that_rule_and_no_other(franchise_heavy_team):
    """Exactly one problem, and it is the franchise limit.

    Assert that check_rules() returns a list of length 1, and that the one
    message mentions the maximum.
    """
    problems = franchise_heavy_team.check_rules()
    assert len(problems) == 1
    assert "Karachi Kings" in problems[0]
    assert "limit is 7" in problems[0]


def test_a_team_of_ten_is_refused(legal_team):
    """Remove a player from the legal team, then validate it."""
    legal_team.players.pop()
    assert len(legal_team.players) == 10
    with pytest.raises(InvalidTeamError):
        legal_team.validate()


def test_a_team_with_no_captain_is_refused(legal_team):
    """Set legal_team.captain to None, then validate it."""
    legal_team.captain = None
    with pytest.raises(InvalidTeamError):
        legal_team.validate()


def test_unknown_player_id_raises(players):
    """find_player(players, "P999") raises PlayerNotFoundError."""
    with pytest.raises(PlayerNotFoundError):
        find_player(players, "P999")
