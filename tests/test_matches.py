import unittest

from dugout import matches


def delivery(batter, off_bat, **extra):
    d = {"batter": batter, "bowler": "B", "non_striker": "N", "runs": {"batter": off_bat, "extras": 0, "total": off_bat}}
    if extra:
        d["extras"] = extra
        d["runs"]["extras"] = 1
    return d


def tiny_match(balls):
    return {"innings": [{"team": "X", "overs": [{"over": 0, "deliveries": balls}]}]}


class BallFacedTests(unittest.TestCase):
    def test_normal_ball_is_faced(self):
        self.assertTrue(matches.is_ball_faced(delivery("A", 1)))

    def test_wide_and_noball_not_faced_by_default(self):
        self.assertFalse(matches.is_ball_faced(delivery("A", 0, wides=1)))
        self.assertFalse(matches.is_ball_faced(delivery("A", 0, noballs=1)))

    def test_noball_counts_when_asked(self):
        self.assertTrue(matches.is_ball_faced(delivery("A", 4, noballs=1), count_noballs=True))
        self.assertFalse(matches.is_ball_faced(delivery("A", 0, wides=1), count_noballs=True))


class CardTests(unittest.TestCase):
    def setUp(self):
        self.match = tiny_match(
            [
                delivery("A", 4),
                delivery("A", 6),
                delivery("A", 1),
                delivery("A", 0, wides=1),  # wide: not faced, no bat runs
                delivery("B", 2),
            ]
        )

    def test_batter_card(self):
        card = matches.batter_card(self.match, "A")
        self.assertEqual(card, {"batter": "A", "runs": 11, "balls": 3, "fours": 1, "sixes": 1})

    def test_batter_runs_ignores_other_batters(self):
        self.assertEqual(matches.batter_runs(self.match, "B"), 2)
        self.assertEqual(matches.batter_runs(self.match, "nobody"), 0)

    def test_count_and_extras(self):
        self.assertEqual(matches.count_deliveries(self.match), 5)


class RealFileTests(unittest.TestCase):
    def test_twelve_released_matches_with_two_innings(self):
        season = matches.load_season()
        self.assertGreaterEqual(len(season), 12)   # 13 once the final is in
        for number in range(1, 13):
            self.assertTrue(matches.match_path(number).exists())
        for match in season:
            self.assertEqual(len(match["innings"]), 2)
            self.assertLessEqual(matches.extra_deliveries(match), matches.count_deliveries(match))

    def test_extras_are_counted_not_assumed(self):
        # match 10 was short: 171 deliveries. 171 - 240 would be nonsense.
        match = matches.load_match(matches.match_path(10))
        self.assertEqual(matches.count_deliveries(match), 171)
        self.assertEqual(matches.extra_deliveries(match), 15)

    def test_farhan_hundred_in_match_7(self):
        card = matches.batter_card(matches.load_match(matches.match_path(7)), "Sahibzada Farhan")
        self.assertEqual((card["runs"], card["balls"], card["fours"], card["sixes"]), (106, 56, 7, 8))

    def test_runs_in_card_match_runs_function(self):
        match = matches.load_match(matches.match_path(1))
        name = match["innings"][0]["overs"][0]["deliveries"][0]["batter"]
        self.assertEqual(matches.batter_card(match, name)["runs"], matches.batter_runs(match, name))

    def test_missing_file_raises_data_load_error(self):
        from dugout.errors import DataLoadError

        with self.assertRaises(DataLoadError):
            matches.load_match(matches.match_path(99))


if __name__ == "__main__":
    unittest.main()


class ScorecardTests(unittest.TestCase):
    """Session 6, step 4 and Try it yourself, on match 1."""

    def setUp(self):
        from dugout import matches
        self.m = matches
        self.match = matches.load_match(matches.match_path(1))

    def test_summary_and_innings(self):
        summary = self.m.match_summary(self.match)
        self.assertEqual((summary["winner"], summary["margin"]), ("Lahore Qalandars", "by 69 runs"))
        self.assertEqual(self.m.innings_runs(self.match), {"Lahore Qalandars": 199, "Hyderabad Kingsmen": 130})

    def test_top_scorers(self):
        self.assertEqual(self.m.top_scorers(self.match, 2), [("Fakhar Zaman", 53), ("Haseebullah Khan", 40)])
        self.assertEqual(self.m.batter_card(self.match, "Haseebullah Khan")["balls"], 28)

    def test_bowler_card_dots_wides(self):
        self.assertEqual(self.m.bowler_card(self.match, "Shaheen Shah Afridi"),
                         {"wickets": 1, "conceded": 28, "balls": 24})
        self.assertEqual((self.m.dot_balls(self.match), self.m.wides(self.match)), (81, 9))
        self.assertEqual(self.m.most_expensive_over(self.match)[0], 22)
