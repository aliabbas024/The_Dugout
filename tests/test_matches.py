import unittest

from ali_dugout import matches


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
    def test_every_match_has_two_innings_and_extra_balls(self):
        for number in range(1, 5):
            match = matches.load_match(matches.match_path(number))
            self.assertEqual(len(match["innings"]), 2)
            self.assertGreaterEqual(matches.count_deliveries(match), 240)

    def test_runs_in_card_match_runs_function(self):
        match = matches.load_match(matches.match_path(1))
        name = match["innings"][0]["overs"][0]["deliveries"][0]["batter"]
        self.assertEqual(matches.batter_card(match, name)["runs"], matches.batter_runs(match, name))

    def test_missing_file_raises_data_load_error(self):
        from ali_dugout.errors import DataLoadError

        with self.assertRaises(DataLoadError):
            matches.load_match(matches.match_path(99))


if __name__ == "__main__":
    unittest.main()
