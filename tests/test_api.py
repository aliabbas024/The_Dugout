"""Endpoint tests. Skipped automatically if fastapi / httpx are not installed.

    pip install -r requirements.txt httpx
    python -m unittest discover tests
"""

import json
import unittest

try:
    from fastapi.testclient import TestClient

    from ali_dugout.api import app
    from ali_dugout.loader import DATA_DIR

    HAVE_API = True
except ImportError:  # fastapi or httpx missing
    HAVE_API = False


def team_payload(index, source="good_teams.json", **changes):
    with open(DATA_DIR / source, encoding="utf-8") as f:
        payload = json.load(f)[index]
    payload.update(changes)
    return payload


@unittest.skipUnless(HAVE_API, "fastapi/httpx not installed")
class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        body = self.client.get("/health").json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["players"], 142)

    def test_players_filters(self):
        r = self.client.get("/players", params={"role": "wk"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["count"], 15)
        self.assertEqual(self.client.get("/players", params={"role": "coach"}).status_code, 400)

    def test_player_by_id_and_404(self):
        self.assertEqual(self.client.get("/players/P001").status_code, 200)
        self.assertEqual(self.client.get("/players/P999").status_code, 404)

    def test_sorted_is_not_mistaken_for_an_id(self):
        r = self.client.get("/players/sorted", params={"limit": 2})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["count"], 2)

    def test_franchises(self):
        self.assertEqual(len(self.client.get("/franchises").json()), 8)

    def test_team_lookup_and_credits(self):
        self.assertEqual(self.client.get("/teams/1").status_code, 200)
        self.assertEqual(self.client.get("/teams/1/credits").status_code, 200)
        self.assertEqual(self.client.get("/teams/9999").status_code, 404)

    def test_post_illegal_teams_return_400_never_500(self):
        for index in (0, 1):
            r = self.client.post("/teams", json=team_payload(index, "bad_teams.json"))
            self.assertEqual(r.status_code, 400)
            self.assertTrue(r.json()["detail"]["problems"])

    def test_post_unknown_player_is_400(self):
        payload = team_payload(0, player_ids=["P999"])
        self.assertEqual(self.client.post("/teams", json=payload).status_code, 400)

    def test_post_duplicate_team_is_409(self):
        self.assertEqual(self.client.post("/teams", json=team_payload(0)).status_code, 409)

    def test_post_missing_field_is_422(self):
        self.assertEqual(self.client.post("/teams", json={"team_name": "x"}).status_code, 422)


if __name__ == "__main__":
    unittest.main()
