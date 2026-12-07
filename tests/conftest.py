"""Shared fixtures for every test file.

GIVEN TO YOU. pytest finds this file on its own: you never import it.

A fixture is a named thing a test can ask for. Write `legal_team` in a test's
brackets and pytest runs the function below and hands you what it returns.
Every test gets a fresh one, so one test cannot spoil the next.
"""

import numpy as np
import pytest

from dugout.loader import load_players, load_team
from dugout.models import FantasyTeam

PLAYERS_CSV = "data/players.csv"
MY_TEAM_CSV = "data/my_team.csv"


@pytest.fixture
def players():
    """The whole player pool, as a dict of player_id -> Player."""

    return load_players(PLAYERS_CSV)


@pytest.fixture
def legal_team(players):
    """A team that breaks no rules: the one in data/my_team.csv."""

    return load_team(MY_TEAM_CSV, players)


HEAVY_FRANCHISE = "Karachi Kings"


@pytest.fixture
def franchise_heavy_team(players, legal_team):
    """A team that breaks the franchise rule and nothing else.

    It starts from the legal team and swaps players for Karachi Kings players
    of the same role, so the roles, the size and the budget all stay legal and
    exactly one rule is broken. A fixture that breaks five rules at once
    cannot tell you which rule your code caught.
    """

    picks = list(legal_team.players)
    used = {player.player_id for player in picks}

    def from_karachi():
        return sum(1 for p in picks if p.franchise == HEAVY_FRANCHISE)

    for i, player in enumerate(picks):
        if from_karachi() >= 8:
            break
        if player.franchise == HEAVY_FRANCHISE:
            continue
        swaps = [
            p for p in players.values()
            if p.franchise == HEAVY_FRANCHISE
            and p.role == player.role
            and p.player_id not in used
        ]
        if swaps:
            swaps.sort(key=lambda p: p.credits)  # cheapest, to stay under budget
            used.discard(player.player_id)
            picks[i] = swaps[0]
            used.add(swaps[0].player_id)

    team = FantasyTeam("Too Loyal", "Test")
    for player in picks:
        team.add_player(player)
    team.set_captain(picks[0], picks[1])
    return team


def card(runs, legal=None, dismissed=False, **counts):
    """Build one tally card by hand, for scoring tests.

    runs is a list of runs off the bat, one entry per ball. Everything the
    card needs but the test does not care about is filled in with zeros.
    """

    runs = np.array(runs)
    if legal is None:
        legal = [1] * len(runs)

    built = {
        "runs_off_bat": runs,
        "legal_ball": np.array(legal),
        "dismissed": dismissed,
        "conceded": np.array([]),
        "bowl_legal": np.array([]),
        "bowl_over": np.array([]),
        "wickets_credited": 0,
        "bowled_or_lbw": 0,
        "catches": 0,
        "stumpings": 0,
        "run_outs": 0,
    }
    built.update(counts)
    return built


@pytest.fixture
def make_card():
    """Hand the card() helper above to any test that asks for it."""

    return card


@pytest.fixture
def legal_body(legal_team):
    """The JSON body that POST /teams expects, for a legal team."""

    return legal_team.to_dict()


@pytest.fixture
def franchise_heavy_body(franchise_heavy_team):
    """The same, for the team with eight players from one franchise."""

    return franchise_heavy_team.to_dict()
