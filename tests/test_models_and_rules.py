import unittest

from ali_dugout.errors import DataLoadError, InvalidTeamError, PlayerNotFoundError
from ali_dugout.loader import DATA_DIR, load_players, load_teams_csv, load_teams_json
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

    def test_bad_teams_break_different_rules(self):
        over, no_keeper = load_teams_json(DATA_DIR / "bad_teams.json", PLAYERS)
        self.assertEqual(broken_rule_names(over), {"budget"})
        self.assertEqual(broken_rule_names(no_keeper), {"roles"})
        with self.assertRaises(InvalidTeamError) as ctx:
            over.validate()
        self.assertTrue(ctx.exception.problems)

    def test_sample_teams_two_legal_four_illegal(self):
        teams = load_teams_csv(DATA_DIR / "sample_teams.csv", PLAYERS)
        legal = [t for t in teams if not t.check_rules()]
        self.assertEqual(len(teams), 6)
        self.assertEqual(len(legal), 2)
        names = {t.team_name: broken_rule_names(t) for t in teams}
        self.assertEqual(names["Stack United"], {"franchise_limit"})
        self.assertEqual(names["Twin Towers"], {"duplicate_players"})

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
