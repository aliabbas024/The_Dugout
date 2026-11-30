import unittest

from ali_dugout import services
from ali_dugout.errors import (
    DuplicateTeamError,
    InvalidTeamError,
    PlayerNotFoundError,
    TeamNotFoundError,
)
from ali_dugout.loader import DATA_DIR, load_players, load_teams_csv, load_teams_json

PLAYERS = load_players()


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.good = load_teams_json(DATA_DIR / "good_teams.json", PLAYERS)
        # sample_teams.csv: two legal teams, then four illegal ones
        self.bad = load_teams_csv(DATA_DIR / "sample_teams.csv", PLAYERS)[2:]

    def test_ids_count_up_from_one(self):
        reg = services.TeamRegistry()
        self.assertEqual([reg.add(t) for t in self.good], [1, 2, 3])
        self.assertEqual(len(reg), 3)

    def test_illegal_team_is_rejected_and_not_stored(self):
        reg = services.TeamRegistry()
        with self.assertRaises(InvalidTeamError):
            reg.add(self.bad[0])
        self.assertEqual(len(reg), 0)

    def test_same_name_twice_is_rejected(self):
        reg = services.TeamRegistry()
        reg.add(self.good[0])
        with self.assertRaises(DuplicateTeamError):
            reg.add(self.good[0])

    def test_unknown_team(self):
        with self.assertRaises(TeamNotFoundError):
            services.TeamRegistry().get(10)


class QueryTests(unittest.TestCase):
    def test_filters_are_case_insensitive(self):
        bats = services.filter_players(PLAYERS, role="bat")
        self.assertEqual(len(bats), 47)
        lq = services.filter_players(PLAYERS, franchise="lahore qalandars")
        self.assertEqual(len(lq), 18)

    def test_bad_role_raises_value_error(self):
        with self.assertRaises(ValueError):
            services.filter_players(PLAYERS, role="coach")

    def test_unknown_player(self):
        with self.assertRaises(PlayerNotFoundError):
            services.find_player(PLAYERS, "P999")

    def test_franchise_summary_adds_up(self):
        summary = services.franchise_summary(PLAYERS)
        self.assertEqual(len(summary), 8)
        self.assertEqual(sum(row["players"] for row in summary.values()), 142)

    def test_sorted_players(self):
        top = services.sorted_players(PLAYERS, order="desc", limit=3)
        self.assertEqual(len(top), 3)
        self.assertGreaterEqual(top[0].credits, top[1].credits)
        low = services.sorted_players(PLAYERS, order="asc", limit=1)[0]
        self.assertLessEqual(low.credits, top[0].credits)
        with self.assertRaises(ValueError):
            services.sorted_players(PLAYERS, order="sideways")

    def test_credits_report_and_league_table(self):
        teams = load_teams_json(DATA_DIR / "good_teams.json", PLAYERS)
        report = services.credits_report(teams[0])
        self.assertEqual(report["credits_used"] + report["credits_remaining"], 100)
        costs = [t.total_credits() for t in services.league_table(teams)]
        self.assertEqual(costs, sorted(costs))
        costs_rev = [t.total_credits() for t in services.league_table(teams, reverse=True)]
        self.assertEqual(costs_rev, sorted(costs, reverse=True))


if __name__ == "__main__":
    unittest.main()
