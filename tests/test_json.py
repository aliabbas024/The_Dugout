"""A team saved and loaded again must be the same team.

The round trip is to_dict() then FantasyTeam.from_dict(saved, players).
Four things are worth checking: the number of players, the credits, the
captain, and that what was saved is ids rather than whole players.

Session 13.
"""

from dugout.models import FantasyTeam


def round_trip(team, players):
    """Save a team to a plain dict and build it again from the player pool."""
    return FantasyTeam.from_dict(team.to_dict(), players)


def test_round_trip_keeps_the_players(legal_team, players):
    """Save the team, load it back, and compare how many players it has."""
    loaded = round_trip(legal_team, players)
    assert len(loaded.players) == len(legal_team.players) == 11
    assert [p.player_id for p in loaded.players] == [p.player_id for p in legal_team.players]


def test_round_trip_keeps_the_credits(legal_team, players):
    """The same, for total_credits()."""
    loaded = round_trip(legal_team, players)
    assert loaded.total_credits() == legal_team.total_credits()


def test_round_trip_keeps_the_captain(legal_team, players):
    """Compare captain and vice-captain by player_id, not by object."""
    loaded = round_trip(legal_team, players)
    assert loaded.captain.player_id == legal_team.captain.player_id
    assert loaded.vice_captain.player_id == legal_team.vice_captain.player_id


def test_to_dict_saves_ids_not_whole_players(legal_team):
    """The pool is already in players.csv; saving it twice lets copies disagree.

    Assert that every entry in saved["player_ids"] is a string.
    """
    saved = legal_team.to_dict()
    assert len(saved["player_ids"]) == 11
    assert all(isinstance(player_id, str) for player_id in saved["player_ids"])
