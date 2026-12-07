"""Tests for the season questions (Session 11) and the report/leaderboard (Session 12)."""

import unittest

import pandas as pd

from dugout import report, season
from dugout.loader import DATA_DIR, load_players, load_teams
from dugout.matches import load_season
from dugout.tally import player_roles
from tests.season12 import season_after_match12

PLAYERS = load_players()
DELIVERIES = season.add_flags(season.load_deliveries())


class SeasonTests(unittest.TestCase):
    def test_loaded_with_empty_strings_not_nan(self):
        self.assertEqual(DELIVERIES.shape[0], 7672)
        self.assertFalse(DELIVERIES[season.TEXT_COLUMNS].isna().any().any())

    def test_a_leg_bye_is_not_a_dot(self):
        leg_byes = DELIVERIES[(DELIVERIES["runs_off_bat"] == 0) & (DELIVERIES["legbyes"] > 0)]
        self.assertTrue(len(leg_byes) > 0)
        self.assertFalse(leg_byes["is_dot"].any())

    def test_the_six_answers(self):
        sixes = season.most_sixes(DELIVERIES)
        self.assertEqual((sixes.index[0], sixes.iloc[0]), ("Hassan Nawaz", 28))
        dots = season.most_dot_balls(DELIVERIES)
        self.assertEqual((dots.index[0], dots.iloc[0]), ("Shaheen Shah Afridi", 114))
        venues = season.highest_scoring_venue(DELIVERIES)
        self.assertEqual(venues.index[0], "Rawalpindi Cricket Stadium")
        self.assertEqual(venues["runs_per_match"].iloc[0], 364.2)
        self.assertEqual(venues.index[-1], "Gaddafi Stadium, Lahore")   # most runs, lowest rate
        self.assertEqual(list(season.run_rate_by_phase(DELIVERIES)), [9.14, 8.36, 10.97])
        fastest = season.strike_rates(DELIVERIES)
        self.assertEqual((fastest.index[0], fastest["strike_rate"].iloc[0]), ("Hassan Nawaz", 163.52))
        wickets = season.wickets_by_bowler(DELIVERIES)
        self.assertEqual((wickets.index[0], wickets.iloc[0]), ("Shaheen Shah Afridi", 19))

    def test_own_questions_run(self):
        self.assertFalse(season.best_against(DELIVERIES, "Lahore Qalandars").empty)
        self.assertTrue((season.death_over_economy(DELIVERIES)["legal_balls"] >= 60).all())
        self.assertEqual(list(season.setting_vs_chasing(DELIVERIES).index), ["setting", "chasing"])


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = report.build_report(DELIVERIES, PLAYERS)
        cls.reference = pd.read_csv(DATA_DIR / "reference_report.csv")

    def test_left_merge_keeps_all_127(self):
        self.assertEqual(len(self.report), 127)
        self.assertEqual(int(self.report["credits"].notna().sum()), 78)
        self.assertTrue(self.report.loc[self.report["credits"].isna(), "points_per_credit"].isna().all())

    def test_columns_and_order(self):
        self.assertEqual(list(self.report.columns), list(self.reference.columns))

    def test_matches_reference(self):
        mine = self.report.set_index("player").sort_index()
        ref = self.reference.set_index("player").sort_index()
        pd.testing.assert_frame_equal(mine, ref, check_dtype=False, atol=0.051)

    def test_bonuses_come_from_single_matches(self):
        # Fakhar Zaman made 439 runs but no hundred: a season-summed milestone would give 32.
        tallies = report.add_match_points(report.per_match_tallies(DELIVERIES), player_roles(PLAYERS))
        fakhar = tallies[tallies["player"] == "Fakhar Zaman"]
        self.assertLess(fakhar["runs"].max(), 100)

    def test_best_value_drops_unbuyable_players(self):
        value = report.best_value(self.report)
        self.assertTrue(value["credits"].notna().all())
        self.assertEqual(value["player"].iloc[0], "Faheem Ashraf")

    def test_leaderboard_is_the_official_one(self):
        teams = load_teams(DATA_DIR / "class_teams.csv", PLAYERS)
        mine = report.class_leaderboard(teams, season_after_match12(), player_roles(PLAYERS))
        official = pd.read_csv(DATA_DIR / "leaderboard_after_match12.csv")
        pd.testing.assert_frame_equal(mine[official.columns], official, check_dtype=False)


if __name__ == "__main__":
    unittest.main()
