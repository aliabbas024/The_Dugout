"""Custom exceptions (session 3.1). Catch these specifically instead of a bare Exception."""


class DugoutError(Exception):
    """Base class for every error this project raises on purpose."""


class DataLoadError(DugoutError):
    """A data file is missing, malformed or has a bad value."""


class PlayerNotFoundError(DugoutError):
    """A player ID is not in the player pool. `player_id` carries the ID that was asked for."""

    def __init__(self, player_id):
        self.player_id = player_id
        super().__init__(f"No player with id {player_id}")


class TeamNotFoundError(DugoutError):
    """A team ID is not registered."""


class DuplicateTeamError(DugoutError):
    """A team with the same name is already registered."""


class InvalidTeamError(DugoutError):
    """A team breaks one or more league rules. `problems` lists every broken rule.

    The list travels with the error, so the API can send it back as JSON (Session 8).
    """

    def __init__(self, problems, team_name=None):
        self.problems = list(problems)
        self.team_name = team_name
        joined = "; ".join(self.problems)
        super().__init__(f"{team_name} is not a legal team: {joined}" if team_name else joined)

    def worst_problem(self):
        """The first problem found, for a one-line summary (Lab 5, try it yourself)."""
        return self.problems[0] if self.problems else ""
