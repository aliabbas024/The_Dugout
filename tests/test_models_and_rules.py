import json
import unittest

from ali_dugout.errors import DataLoadError, InvalidTeamError, PlayerNotFoundError
from ali_dugout.loader import DATA_DIR, load_players, load_team, load_teams_csv, load_teams_json
from ali_dugout.models import FantasyTeam, Player
from ali_dugout.rules import broken_rule_names

PLAYERS = load_players()


def team_from_ids(ids, captain=0, vice=1, name="T", owner="O"):
    team = FantasyTeam(name, owner)
    for pid in ids:
        team.add_player(PLAYERS[pid])
    team.set_captain(
        PLAYERS[ids[captain]] if captain is not None else None,
        PLAYERS[ids[vice]] if vice is not None else None,
    )
    return team


class PlayerTests(unittest.TestCase):
    def test_pool_size_and_roles(self):
        self.assertEqual(len(PLAYERS), 142)
        counts = {}
        for p in PLAYERS.values():
            counts[p.role] = counts.get(p.role, 0) + 1
        self.assertEqual(counts, {"WK": 15, "BAT": 47, "AR": 22, "BOWL": 58})

    def test_from_row_converts_credits_to_float(self):
        p = Player.from_row(
            {"player_id": "X1", "name": "A", "role": "bat", "franchise": "F", "credits": "9.5"}
        )
        self.assertEqual(p.credits, 9.5)
        self.assertEqual(p.role, "BAT")

    def test_from_row_rejects_bad_data(self):
        with self.assertRaises(DataLoadError):
            Player.from_row({"player_id": "X", "name": "A", "role": "COACH", "franchise": "F", "credits": "1"})
        with self.assertRaises(DataLoadError):
            Player.from_row({"player_id": "X", "name": "A", "role": "BAT", "franchise": "F", "credits": "abc"})
        with self.assertRaises(DataLoadError):
            Player.from_row({"player_id": "X"})


class TeamTests(unittest.TestCase):
    def test_empty_team_credits(self):
        team = FantasyTeam("Empty", "Nobody")
        self.assertEqual(team.total_credits(), 0)
        self.assertEqual(team.remaining_credits(), 100)

    def test_round_trip_to_dict_from_dict(self):
        good = load_teams_json(DATA_DIR / "good_teams.json", PLAYERS)[0]
        rebuilt = FantasyTeam.from_dict(good.to_dict(), PLAYERS)
        self.assertEqual(rebuilt.to_dict(), good.to_dict())
        self.assertEqual(rebuilt.total_credits(), good.total_credits())

    def test_from_dict_unknown_player(self):
        data = {"team_name": "T", "owner": "O", "player_ids": ["P999"], "captain_id": None}
        with self.assertRaises(PlayerNotFoundError):
            FantasyTeam.from_dict(data, PLAYERS)

    def test_str_mentions_name_size_and_cost(self):
        good = load_teams_json(DATA_DIR / "good_teams.json", PLAYERS)[0]
        text = str(good)
        self.assertIn(good.team_name, text)
        self.assertIn("Size: 11", text)


class RuleTests(unittest.TestCase):
    def test_good_teams_are_legal(self):
        for team in load_teams_json(DATA_DIR / "good_teams.json", PLAYERS):
            self.assertEqual(team.check_rules(), [], team.team_name)
            team.validate()  # must not raise

    def test_bad_teams_each_break_a_different_rule(self):
        expected = {
            "Over the Moon": {"budget"},
            "Twelfth Man": {"player_count"},
            "Three Gloves": {"roles"},
            "Pindi Boys": {"franchise_limit"},
            "Absent Skipper": {"captains_in_team"},
        }
        with open(DATA_DIR / "bad_teams.json", encoding="utf-8") as f:
            entries = {entry["team_name"]: entry for entry in json.load(f)}
        for name, rules_broken in expected.items():
            team = FantasyTeam.from_dict(entries[name], PLAYERS)
            self.assertEqual(broken_rule_names(team), rules_broken, name)
            with self.assertRaises(InvalidTeamError) as ctx:
                team.validate()
            self.assertTrue(ctx.exception.problems)
        # The sixth names a player who does not exist
        with self.assertRaises(PlayerNotFoundError):
            FantasyTeam.from_dict(entries["Ghost Player"], PLAYERS)

    def test_bad_teams_csv_matches_the_json(self):
        with self.assertRaises(PlayerNotFoundError):  # Ghost Player again
            load_teams_csv(DATA_DIR / "bad_teams.csv", PLAYERS)

    def test_sample_teams_two_legal_six_illegal(self):
        # The six class teams plus my two Deliverable 1 test teams (B2).
        teams = load_teams_csv(DATA_DIR / "sample_teams.csv", PLAYERS)
        legal = [t for t in teams if not t.check_rules()]
        self.assertEqual(len(teams), 8)
        self.assertEqual([t.team_name for t in legal], ["Lahore Lions", "Gully Strikers"])
        names = {t.team_name: broken_rule_names(t) for t in teams}
        self.assertEqual(names["Big Spenders"], {"budget"})
        self.assertEqual(names["Qalandar Fans"], {"franchise_limit"})
        self.assertEqual(names["Ten Men"], {"player_count", "captains_in_team"})
        self.assertEqual(names["Double Booked"], {"duplicate_players"})
        self.assertEqual(names["No Gloves"], {"roles"})

    def test_duplicate_rule_names_the_player(self):
        team = {t.team_name: t for t in load_teams_csv(DATA_DIR / "sample_teams.csv", PLAYERS)}
        from ali_dugout.rules import check_no_duplicates
        self.assertEqual(check_no_duplicates(team["Double Booked"]), ["Hunain Shah (P015) is picked 2 times"])
        self.assertEqual(check_no_duplicates(team["Lahore Lions"]), [])

    def test_my_team_is_legal_with_one_credit_left(self):
        mine = load_team(DATA_DIR / "my_team.csv", PLAYERS)
        self.assertEqual((mine.team_name, mine.check_rules(), mine.remaining_credits()), ("Ali XI", [], 1.0))

    def test_league_ranks_and_filters(self):
        from ali_dugout.models import League
        league = League("Test")
        for team in load_teams_csv(DATA_DIR / "sample_teams.csv", PLAYERS):
            league.add_team(team)
        cheapest_first = [t.total_credits() for t in league.rank_teams()]
        self.assertEqual(cheapest_first, sorted(cheapest_first))
        self.assertEqual(league.rank_teams(reverse=True)[0].team_name, "Big Spenders")
        self.assertEqual(len(league.legal_teams()), 2)
        self.assertEqual(league.find_team("Ayesha").team_name, "Lahore Lions")
        self.assertIsNone(league.find_team("Nobody"))

    def test_validate_names_the_team(self):
        big = load_teams_csv(DATA_DIR / "sample_teams.csv", PLAYERS)[2]
        with self.assertRaises(InvalidTeamError) as ctx:
            big.validate()
        self.assertEqual(ctx.exception.team_name, "Big Spenders")
        self.assertTrue(str(ctx.exception).startswith("Big Spenders is not a legal team: "))
        self.assertEqual(ctx.exception.worst_problem(), ctx.exception.problems[0])

    def test_course_csv_layout_loads_captains(self):
        lions = load_team(DATA_DIR / "class_teams.csv", PLAYERS)
        self.assertEqual(lions.team_name, "Lahore Lions")
        self.assertEqual((lions.captain.player_id, lions.vice_captain.player_id), ("P089", "P068"))

    def test_wrong_size(self):
        team = FantasyTeam("Short", "O")
        team.add_player(PLAYERS["P001"])
        self.assertIn("player_count", broken_rule_names(team))

    def test_captain_rules(self):
        legal = load_teams_json(DATA_DIR / "good_teams.json", PLAYERS)[0]
        ids = [p.player_id for p in legal.players]

        no_captain = team_from_ids(ids, captain=None, vice=None)
        self.assertEqual(broken_rule_names(no_captain), {"captains"})

        same = team_from_ids(ids, captain=0, vice=0)
        self.assertEqual(broken_rule_names(same), {"captain_vice_distinct"})

        outsider = team_from_ids(ids)
        outsider.captain = next(p for p in PLAYERS.values() if p.player_id not in ids)
        self.assertEqual(broken_rule_names(outsider), {"captains_in_team"})


if __name__ == "__main__":
    unittest.main()
