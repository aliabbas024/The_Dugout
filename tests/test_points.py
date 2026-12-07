"""Tests for the points engine (Sessions 9 and 10) and the seven agreed edge cases.

check_points.py runs the course's 42 checks; these add the rules that are easy to break
quietly (the captain doubled twice, run outs as wickets) and one test per decision.
"""

import unittest

import numpy as np

from dugout import points as pts
from dugout.loader import DATA_DIR, load_players, load_team, load_teams
from dugout.matches import load_match, load_season, match_path
from dugout.models import FantasyTeam
from dugout.tally import player_roles
from tests.season12 import season_after_match12

PLAYERS = load_players()
ROLES = player_roles(PLAYERS)


def card(runs=(), legal=None, dismissed=False, conceded=(), bowl_legal=None, bowl_over=(),
         wickets=0, bowled_or_lbw=0, catches=0, stumpings=0, run_outs=0):
    """A hand-built tally card, shaped like the ones tally.match_arrays returns."""
    runs = np.array(runs, dtype=int)
    conceded = np.array(conceded, dtype=int)
    return {
        "runs_off_bat": runs,
        "legal_ball": np.ones_like(runs) if legal is None else np.array(legal),
        "dismissed": dismissed,
        "conceded": conceded,
        "bowl_legal": np.ones_like(conceded) if bowl_legal is None else np.array(bowl_legal),
        "bowl_over": np.array(bowl_over, dtype=int),
        "wickets_credited": wickets,
        "bowled_or_lbw": bowled_or_lbw,
        "catches": catches,
        "stumpings": stumpings,
        "run_outs": run_outs,
    }


def ball(batter, bowler, off_bat=0, extras=None, wicket=None):
    d = {"batter": batter, "bowler": bowler, "non_striker": "N",
         "runs": {"batter": off_bat, "extras": 0, "total": off_bat}}
    if extras:
        d["extras"] = extras
    if wicket:
        d["wickets"] = [wicket]
    return d


def one_over_match(balls, super_over_balls=None):
    innings = [{"team": "X", "overs": [{"over": 0, "deliveries": balls}]}]
    if super_over_balls:
        innings.append({"team": "X", "super_over": True,
                        "overs": [{"over": 0, "deliveries": super_over_balls}]})
    return {"innings": innings}


class BattingRuleTests(unittest.TestCase):
    def test_highest_bonus_only(self):
        self.assertEqual(pts.highest_bonus(106, pts.RUNS_BONUS), 32)   # not 56
        self.assertEqual(pts.highest_bonus(54, pts.RUNS_BONUS), 16)    # not 24
        self.assertEqual(pts.highest_bonus(30, pts.RUNS_BONUS), 8)
        self.assertEqual(pts.highest_bonus(29, pts.RUNS_BONUS), 0)
        self.assertEqual(pts.highest_bonus(5, pts.HAUL_BONUS), 16)

    def test_duck_needs_all_four_conditions(self):
        self.assertTrue(pts.is_duck(np.array([0]), np.array([1]), True, "BAT"))
        self.assertFalse(pts.is_duck(np.array([0]), np.array([1]), True, "BOWL"))   # bowler forgiven
        self.assertFalse(pts.is_duck(np.array([0]), np.array([1]), False, "BAT"))   # not out
        self.assertFalse(pts.is_duck(np.array([0]), np.array([0]), True, "BAT"))    # never faced

    def test_extras_are_not_the_batters_runs_and_wides_not_faced(self):
        c = card(runs=[4, 0, 1], legal=[1, 0, 1])
        self.assertEqual(pts.balls_faced(c["legal_ball"]), 2)
        self.assertEqual(pts.strike_rate(c["runs_off_bat"], c["legal_ball"]), 250.0)
        self.assertEqual(pts.strike_rate(np.array([], dtype=int), np.array([], dtype=int)), 0.0)

    def test_shamyl_hussain_by_hand(self):
        runs = [6, 6, 6, 4, 4, 4] + [1] * 24 + [0] * 8
        c = card(runs=runs, dismissed=True)
        self.assertEqual(pts.total_runs(c["runs_off_bat"]), 54)
        self.assertEqual(pts.batting_points(c, "BAT"), 79)


class BowlingRuleTests(unittest.TestCase):
    def test_maiden_needs_six_legal_balls_and_nothing_conceded(self):
        maiden = card(conceded=[0] * 6, bowl_over=[3] * 6)
        unfinished = card(conceded=[0] * 5, bowl_over=[3] * 5)
        with_a_wide = card(conceded=[0, 1, 0, 0, 0, 0, 0], bowl_legal=[1, 0, 1, 1, 1, 1, 1], bowl_over=[3] * 7)
        self.assertEqual(pts.maiden_overs(maiden["conceded"], maiden["bowl_legal"], maiden["bowl_over"]), 1)
        self.assertEqual(pts.maiden_overs(unfinished["conceded"], unfinished["bowl_legal"], unfinished["bowl_over"]), 0)
        self.assertEqual(pts.maiden_overs(with_a_wide["conceded"], with_a_wide["bowl_legal"], with_a_wide["bowl_over"]), 0)

    def test_bowling_points(self):
        c = card(conceded=[0] * 6 + [1] * 18, bowl_over=[0] * 6 + [1] * 6 + [2] * 6 + [3] * 6,
                 wickets=4, bowled_or_lbw=1)
        self.assertEqual(pts.bowling_points(c), 4 * 25 + 8 + 12 + 8)
        self.assertEqual(pts.overs_bowled(c["bowl_legal"]), 4.0)
        self.assertEqual(pts.economy(c["conceded"], c["bowl_legal"]), 4.5)

    def test_fielding(self):
        self.assertEqual(pts.fielding_points(card(catches=2, stumpings=1, run_outs=1)), 16 + 12 + 6)


class SevenDecisionTests(unittest.TestCase):
    """docs/fantasy_rules.md, one test per decision."""

    def test_1_super_over_does_not_count(self):
        match = one_over_match([ball("A", "B", 1)], super_over_balls=[ball("A", "B", 6)])
        self.assertEqual(pts.score_match(match, {"A": "BAT"})["A"]["batting"], 1)

    def test_2_wide_is_not_faced_but_is_charged_to_the_bowler(self):
        match = one_over_match([ball("A", "B", 0, extras={"wides": 1}), ball("A", "B", 2)])
        from dugout.tally import match_arrays
        cards = match_arrays(match)
        self.assertEqual(int(cards["A"]["legal_ball"].sum()), 1)
        self.assertEqual(int(cards["B"]["conceded"].sum()), 3)

    def test_3_run_out_is_nobodys_wicket(self):
        match = one_over_match([ball("A", "B", 0, wicket={
            "player_out": "A", "kind": "run out", "fielders": [{"name": "F"}]})])
        scored = pts.score_match(match, {})
        self.assertEqual(scored["B"]["bowling"], 0)
        self.assertEqual(scored["F"]["fielding"], 6)

    def test_4_caught_and_bowled_catch_goes_to_the_bowler(self):
        match = one_over_match([ball("A", "B", 0, wicket={"player_out": "A", "kind": "caught and bowled"})])
        scored = pts.score_match(match, {"B": "BOWL"})
        self.assertEqual(scored["B"]["bowling"], 25)
        self.assertEqual(scored["B"]["fielding"], 8)

    def test_5_two_fielders_in_a_run_out_first_named_gets_it(self):
        match = one_over_match([ball("A", "B", 0, wicket={
            "player_out": "A", "kind": "run out", "fielders": [{"name": "F1"}, {"name": "F2"}]})])
        scored = pts.score_match(match, {})
        self.assertEqual(scored["F1"]["fielding"], 6)
        self.assertNotIn("F2", scored)

    def test_6_no_result_match_is_still_scored(self):
        match = one_over_match([ball("A", "B", 4)])
        match["info"] = {"outcome": {"result": "no result"}}
        self.assertEqual(pts.score_match(match, {})["A"]["total"], 5)

    def test_7_unknown_player_is_treated_as_bat(self):
        match = one_over_match([ball("Stranger", "B", 0, wicket={"player_out": "Stranger", "kind": "bowled"})])
        self.assertEqual(pts.score_match(match, {})["Stranger"]["batting"], -2)


class EngineTests(unittest.TestCase):
    def test_shadab_khan_match_8(self):
        scored = pts.score_match(load_match(match_path(8)), ROLES)
        self.assertEqual(scored["Shadab Khan"],
                         {"batting": 98, "bowling": 87, "fielding": 8, "total": 193, "role": "AR"})

    def test_captain_counted_exactly_once(self):
        team = load_team(DATA_DIR / "class_teams.csv", PLAYERS)   # Ayesha's Lahore Lions
        match = load_match(match_path(1))
        result = pts.team_match_points(team, match, ROLES)
        rows = {row["player_id"]: row for row in result["players"]}
        captain = rows[team.captain.player_id]
        self.assertEqual(captain["multiplier"], 2.0)
        self.assertEqual(captain["points"], captain["base"] * 2)
        self.assertEqual(result["total"], sum(row["points"] for row in result["players"]))

    def test_rested_picks_still_appear_with_zero(self):
        team = load_team(DATA_DIR / "class_teams.csv", PLAYERS)
        result = pts.team_match_points(team, load_match(match_path(1)), ROLES)
        self.assertEqual(len(result["players"]), 11)
        rested = [row for row in result["players"] if not row["played"]]
        self.assertTrue(rested)
        self.assertTrue(all(row["points"] == 0 for row in rested))

    def test_multiplier_compares_ids_not_objects(self):
        team = load_team(DATA_DIR / "class_teams.csv", PLAYERS)
        rebuilt = FantasyTeam.from_dict(team.to_dict(), load_players())   # new Player objects
        self.assertEqual(pts.multiplier_for(team.captain, rebuilt), 2.0)
        self.assertEqual(pts.multiplier_for(team.vice_captain, rebuilt), 1.5)

    def test_class_season_totals(self):
        season = season_after_match12()   # the brief's totals are after match 12
        totals = {t.owner: pts.team_season_points(t, season, ROLES)["total"]
                  for t in load_teams(DATA_DIR / "class_teams.csv", PLAYERS)}
        self.assertEqual(totals, {"Bilal": 2172.5, "Zainab": 1845.5, "Usman": 1524.0,
                                  "Hamza": 1383.5, "Ayesha": 1359.5, "Hira": 1102.5,
                                  "Fatima": 707.0})

    def test_points_endpoint_function(self):
        # Calls the route function directly, so it runs even without httpx installed.
        from fastapi import HTTPException

        from tests.api_helper import fresh_api

        from unittest import mock

        api = fresh_api()
        with mock.patch.object(api, "SEASON", season_after_match12()):
            body = api.team_points(1)
        self.assertEqual((body["owner"], body["total_points"], body["matches_played"]), ("Ayesha", 1359.5, 12))
        self.assertEqual(body["per_match"][:3], [278.5, 33.0, 170.0])
        with self.assertRaises(HTTPException) as ctx:
            api.team_points(9999)
        self.assertEqual(ctx.exception.status_code, 404)


if __name__ == "__main__":
    unittest.main()
