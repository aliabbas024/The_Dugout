"""Tests on my twist, Auto-pick (dugout/twist.py).

The shape the brief asks for:

    one test that it obeys the league rules
    one test that the number it produces is better than doing nothing

plus one that the twist is reachable from the API, because a twist that only
works in Python does not count.

Session 14 and Session 15.
"""

import pytest
from fastapi.testclient import TestClient

from dugout.api import app
from dugout.matches import load_season
from dugout.models import FantasyTeam
from dugout.points import team_season_points
from dugout.tally import player_roles
from dugout.twist import best_legal_xi


@pytest.fixture
def season():
    """The released matches, oldest first."""
    return load_season()


def test_my_twist_obeys_the_rules(players, season):
    """The league's own checker is the judge, not my opinion of the answer.

    The suggested XI is rebuilt from its saved ids, so the check runs on a real
    FantasyTeam rather than on whatever the twist says about itself.
    """
    suggestion = best_legal_xi(players, season, player_roles(players))
    rebuilt = FantasyTeam.from_dict(suggestion["team"], players)
    assert len(rebuilt.players) == 11
    assert rebuilt.check_rules() == []


def test_my_twist_is_better_than_doing_nothing(players, legal_team, season):
    """It must out-score the XI I picked by hand (data/my_team.csv).

    Both teams are scored by the same engine over the same matches, and the
    suggested total is worked out again here rather than trusted.
    """
    roles = player_roles(players)
    suggestion = best_legal_xi(players, season, roles)
    rebuilt = FantasyTeam.from_dict(suggestion["team"], players)

    suggested = team_season_points(rebuilt, season, roles)["total"]
    mine = team_season_points(legal_team, season, roles)["total"]
    assert suggested == suggestion["expected_points"]
    assert suggested > mine


def test_the_twist_endpoint_answers():
    """GET /autopick returns the XI; /teams/9999/suggest is a 404, not a 500."""
    client = TestClient(app)
    response = client.get("/autopick")
    assert response.status_code == 200
    body = response.json()
    assert len(body["players"]) == 11
    assert body["rule_problems"] == []
    assert body["credits_used"] <= 100

    assert client.get("/teams/9999/suggest").status_code == 404
