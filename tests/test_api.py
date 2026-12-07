"""API tests with TestClient.

No server, no port, no uvicorn. TestClient calls the app directly.

Two fixtures give ready-made request bodies:

    legal_body             a legal XI, as POST /teams expects it
    franchise_heavy_body   the same with eight from one franchise

The API saves registered teams to a file. These tests point that file at a
temporary folder, so running the suite never writes data/teams.json, and every
team posted here gets a name of its own, so a second run cannot hit a 409.
Each test asserts on the team id its own POST returned, never on how many
teams exist.

Sessions 13 and 14.
"""

import tempfile
import uuid
from pathlib import Path

from fastapi.testclient import TestClient

import dugout.api as api_module
from dugout.api import app

_SAVED_TEAMS = tempfile.TemporaryDirectory()
api_module.TEAMS_JSON = Path(_SAVED_TEAMS.name) / "teams.json"

client = TestClient(app)


def unique_name(body):
    """The same body under a team name nobody has used yet."""
    return {**body, "team_name": f"Test XI {uuid.uuid4().hex[:8]}"}


def test_health_is_ok():
    """200, and the body says status ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_players_filter_returns_only_bowlers():
    """GET /players?role=BOWL gives a non-empty list, all of them BOWL.

    Checks that it is not empty as well. A filter that returns nothing passes
    an "all of them are bowlers" test without doing any work.
    """
    response = client.get("/players", params={"role": "BOWL"})
    assert response.status_code == 200
    found = response.json()["players"]
    assert len(found) > 0
    assert all(player["role"] == "BOWL" for player in found)


def test_unknown_player_is_404():
    """GET /players/P999."""
    response = client.get("/players/P999")
    assert response.status_code == 404
    assert "P999" in response.json()["detail"]


def test_a_legal_team_is_registered(legal_body):
    """201, the credits add up to 100, and the team can be fetched back."""
    body = unique_name(legal_body)
    response = client.post("/teams", json=body)
    assert response.status_code == 201
    created = response.json()
    assert created["credits_used"] + created["credits_left"] == 100

    fetched = client.get(f"/teams/{created['team_id']}")
    assert fetched.status_code == 200
    assert fetched.json()["team_name"] == body["team_name"]


def test_a_franchise_heavy_team_is_refused(franchise_heavy_body):
    """400, and the message names the rule that was broken."""
    response = client.post("/teams", json=unique_name(franchise_heavy_body))
    assert response.status_code == 400
    broken = [problem["rule"] for problem in response.json()["detail"]["rules"]]
    assert broken == ["franchise_limit"]


def test_an_unknown_player_id_in_a_team_is_404(legal_body):
    """Copy legal_body, put P999 in the player list, and post it."""
    body = unique_name(legal_body)
    keep = {body["captain_id"], body["vice_captain_id"]}
    ids = list(body["player_ids"])
    swap_at = next(i for i, pid in enumerate(ids) if pid not in keep)
    ids[swap_at] = "P999"
    body["player_ids"] = ids

    response = client.post("/teams", json=body)
    assert response.status_code == 404
    assert "P999" in response.json()["detail"]


def test_a_team_that_was_never_registered_is_404():
    """GET /teams/9999."""
    response = client.get("/teams/9999")
    assert response.status_code == 404
