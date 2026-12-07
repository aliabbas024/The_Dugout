"""Endpoint tests through HTTP. Skipped automatically if fastapi / httpx are not installed.

    pip install -r requirements.txt
    python -m unittest discover tests

ApiFunctionTests below call the route functions directly, so the API's behaviour is still
covered when httpx is missing.
"""

import json
import unittest

from fastapi import HTTPException
from pydantic import ValidationError

from dugout.loader import DATA_DIR, read_team_entries
from tests.api_helper import fresh_api
from tests.season12 import season_after_match12

try:
    from fastapi.testclient import TestClient

    HAVE_CLIENT = True
# Starlette raises RuntimeError (not ImportError) when httpx is missing.
except (ImportError, RuntimeError):
    HAVE_CLIENT = False


def entry(index, source="good_teams.json", **changes):
    """A POST /teams body straight from a course file (captain / vice_captain keys)."""
    with open(DATA_DIR / source, encoding="utf-8") as f:
        body = json.load(f)[index]
    body.update(changes)
    return body


class ApiFunctionTests(unittest.TestCase):
    """The Deliverable 2 checks, calling the route functions without HTTP."""

    def setUp(self):
        self.api = fresh_api()

    def post(self, body):
        """Status code and reply, the way the HTTP layer would produce them."""
        try:
            team_in = self.api.TeamIn.model_validate(body)
        except ValidationError:
            return 422, None
        try:
            return 201, self.api.register_team(team_in)
        except HTTPException as err:
            return err.status_code, err.detail

    def test_the_three_good_teams_were_registered(self):
        self.assertEqual(len(self.api.REGISTRY), 3)
        team = self.api.get_team(1)
        self.assertEqual((team["team_name"], team["credits_used"], team["credits_left"]),
                         ("Lahore Lions", 100.0, 0.0))
        self.assertEqual(team["captain"], "Babar Azam")

    def test_six_bad_teams(self):
        expected = {"Over the Moon": 400, "Twelfth Man": 400, "Three Gloves": 400,
                    "Pindi Boys": 400, "Absent Skipper": 400, "Ghost Player": 404}
        for bad in read_team_entries(DATA_DIR / "bad_teams.json"):
            status, detail = self.post(bad)
            self.assertEqual(status, expected[bad["team_name"]], bad["team_name"])
            if status == 400:
                self.assertTrue(detail["problems"])
                self.assertEqual(len(detail["rules"]), len(detail["problems"]))
        self.assertEqual(self.post(entry(5, "bad_teams.json"))[1], "No player with id P999")

    def test_same_name_twice_is_409(self):
        self.assertEqual(self.post(entry(0))[0], 409)

    def test_my_id_keys_work_too(self):
        body = entry(0, team_name="Renamed")
        body["captain_id"] = body.pop("captain")
        body["vice_captain_id"] = body.pop("vice_captain")
        self.assertEqual(self.post(body)[0], 201)

    def test_wrong_shapes_are_422(self):
        self.assertEqual(self.post({"team_name": "x"})[0], 422)
        self.assertEqual(self.post(entry(0, player_ids="P001;P002"))[0], 422)
        self.assertEqual(self.post(entry(0, player_ids=["P001"] * 50))[0], 422)

    def test_registered_teams_are_saved(self):
        self.assertEqual(self.post(entry(0, team_name="Saved XI"))[0], 201)
        saved = read_team_entries(self.api.TEAMS_JSON)
        self.assertEqual([t["team_name"] for t in saved][-1], "Saved XI")
        self.assertEqual(len(saved), 4)

    def test_player_filters(self):
        self.assertEqual(self.api.list_players(role=["BOWL"], franchise=None, max_credits=None)["count"], 58)
        both = self.api.list_players(role=["bowl"], franchise="karachi kings", max_credits=None)
        self.assertEqual(both["count"], 9)
        self.assertEqual(self.api.list_players(role=["BAT", "AR"], franchise=None, max_credits=None)["count"], 69)
        cheap = self.api.list_players(role=None, franchise=None, max_credits=7)["players"]
        self.assertTrue(cheap and all(p["credits"] <= 7 for p in cheap))

    def test_player_lookup(self):
        self.assertEqual(self.api.get_player("p089")["name"], "Babar Azam")
        with self.assertRaises(HTTPException) as ctx:
            self.api.get_player("P999")
        self.assertEqual(ctx.exception.status_code, 404)


@unittest.skipUnless(HAVE_CLIENT, "httpx not installed")
class ApiHttpTests(unittest.TestCase):
    def setUp(self):
        self.api = fresh_api()
        self.client = TestClient(self.api.app)

    def test_health(self):
        body = self.client.get("/health").json()
        self.assertEqual((body["status"], body["players"], body["teams"]), ("ok", 142, 3))

    def test_players_filters(self):
        self.assertEqual(self.client.get("/players").json()["count"], 142)
        self.assertEqual(self.client.get("/players", params={"role": "wk"}).json()["count"], 15)
        self.assertEqual(self.client.get("/players", params={"role": "coach"}).status_code, 400)

    def test_player_by_id_and_404(self):
        self.assertEqual(self.client.get("/players/P001").status_code, 200)
        self.assertEqual(self.client.get("/players/P999").status_code, 404)

    def test_sorted_is_not_mistaken_for_an_id(self):
        r = self.client.get("/players/sorted", params={"limit": 2})
        self.assertEqual((r.status_code, r.json()["count"]), (200, 2))

    def test_franchises(self):
        self.assertEqual(len(self.client.get("/franchises").json()), 8)

    def test_team_lookup_and_credits(self):
        self.assertEqual(self.client.get("/teams/1").status_code, 200)
        self.assertEqual(self.client.get("/teams/1/credits").status_code, 200)
        self.assertEqual(self.client.get("/teams/9999").status_code, 404)
        self.assertEqual(self.client.get("/teams/abc").status_code, 422)

    def test_post_codes(self):
        self.assertEqual(self.client.post("/teams", json=entry(0, "bad_teams.json")).status_code, 400)
        self.assertEqual(self.client.post("/teams", json=entry(5, "bad_teams.json")).status_code, 404)
        self.assertEqual(self.client.post("/teams", json=entry(0)).status_code, 409)
        self.assertEqual(self.client.post("/teams", json={"team_name": "x"}).status_code, 422)

    def test_team_points(self):
        from unittest import mock

        with mock.patch.object(self.api, "SEASON", season_after_match12()):
            body = self.client.get("/teams/1/points").json()
        self.assertEqual((body["owner"], body["total_points"], body["matches_played"]), ("Ayesha", 1359.5, 12))
        self.assertEqual(len(body["players"]), 11)
        self.assertEqual(self.client.get("/teams/9999/points").status_code, 404)


if __name__ == "__main__":
    unittest.main()
