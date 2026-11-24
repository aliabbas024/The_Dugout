"""Custom exceptions (session 3.1). Catch these specifically instead of a bare Exception."""


class DugoutError(Exception):
    """Base class for every error this project raises on purpose."""


class DataLoadError(DugoutError):
    """A data file is missing, malformed or has a bad value."""


class PlayerNotFoundError(DugoutError):
    """A player ID is not in the player pool."""


class TeamNotFoundError(DugoutError):
    """A team ID is not registered."""


class DuplicateTeamError(DugoutError):
    """A team with the same name is already registered."""


class InvalidTeamError(DugoutError):
    """A team breaks one or more league rules. `problems` lists every broken rule."""

    def __init__(self, problems):
        self.problems = list(problems)
        super().__init__("; ".join(self.problems))
