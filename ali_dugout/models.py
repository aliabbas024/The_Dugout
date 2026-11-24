"""Player and FantasyTeam classes (sessions 1-2, 4)."""

from .constants import MAX_CREDITS, VALID_ROLES
from .errors import DataLoadError, InvalidTeamError, PlayerNotFoundError
from . import rules


class Player:
    def __init__(self, player_id, name, role, franchise, credits):
        self.player_id = player_id
        self.name = name
        self.role = role
        self.franchise = franchise
        self.credits = credits

    @classmethod
    def from_row(cls, row):
        """Build a Player from one csv.DictReader row. Credits arrive as text, so convert."""
        try:
            role = row["role"].strip().upper()
            if role not in VALID_ROLES:
                raise DataLoadError(f"Unknown role '{role}' for player {row.get('player_id')}")
            return cls(
                player_id=row["player_id"].strip(),
                name=row["name"].strip(),
                role=role,
                franchise=row["franchise"].strip(),
                credits=float(row["credits"]),
            )
        except KeyError as missing:
            raise DataLoadError(f"Player row is missing column {missing}") from None
        except ValueError:
            raise DataLoadError(f"Bad credits value '{row.get('credits')}'") from None

    def to_dict(self):
        return {
            "player_id": self.player_id,
            "name": self.name,
            "role": self.role,
            "franchise": self.franchise,
            "credits": self.credits,
        }

    def __str__(self):
        return f"{self.name} ({self.franchise}, {self.role}, {self.credits} cr)"

    def __repr__(self):
        return f"Player({self.player_id!r}, {self.name!r}, {self.role!r}, {self.franchise!r}, {self.credits})"


class FantasyTeam:
    def __init__(self, team_name, owner):
        self.team_name = team_name
        self.owner = owner
        self.players = []
        self.captain = None
        self.vice_captain = None

    # --- building the team -----------------------------------------------------------------

    def add_player(self, player):
        """Adds without checking rules, so illegal teams can be built and then reported on."""
        self.players.append(player)

    def set_captain(self, captain, vice_captain):
        self.captain = captain
        self.vice_captain = vice_captain

    # --- numbers about the team ------------------------------------------------------------

    def total_credits(self):
        total = 0
        for player in self.players:
            total += player.credits
        return round(total, 1)

    def remaining_credits(self):
        return round(MAX_CREDITS - self.total_credits(), 1)

    def count_by_role(self):
        counts = {"WK": 0, "BAT": 0, "AR": 0, "BOWL": 0}
        for player in self.players:
            counts[player.role] += 1
        return counts

    def franchise_counts(self):
        counts = {}
        for player in self.players:
            counts[player.franchise] = counts.get(player.franchise, 0) + 1
        return counts

    # --- rules -----------------------------------------------------------------------------

    def check_rules(self):
        """Every broken rule as a list of strings (empty list = legal team)."""
        return rules.run_all_rules(self)

    def validate(self):
        """Raise InvalidTeamError listing all problems if the team is illegal."""
        problems = self.check_rules()
        if problems:
            raise InvalidTeamError(problems)

    # --- saving and loading (session 4.1) --------------------------------------------------

    def to_dict(self):
        return {
            "team_name": self.team_name,
            "owner": self.owner,
            "player_ids": [player.player_id for player in self.players],
            "captain_id": self.captain.player_id if self.captain else None,
            "vice_captain_id": self.vice_captain.player_id if self.vice_captain else None,
        }

    @classmethod
    def from_dict(cls, data, players_by_id):
        """Rebuild a team from IDs by looking each one up in the player pool."""

        def lookup(player_id):
            try:
                return players_by_id[player_id]
            except KeyError:
                raise PlayerNotFoundError(f"Player {player_id} not found") from None

        team = cls(data["team_name"], data["owner"])
        for player_id in data["player_ids"]:
            team.add_player(lookup(player_id))
        captain_id = data.get("captain_id")
        vice_id = data.get("vice_captain_id")
        team.set_captain(
            lookup(captain_id) if captain_id else None,
            lookup(vice_id) if vice_id else None,
        )
        return team

    # --- printing --------------------------------------------------------------------------

    def __str__(self):
        size = len(self.players)
        cost = self.total_credits()
        return (
            f"Team: {self.team_name}\n"
            f"Owner: {self.owner}\n"
            f"Size: {size}\n"
            f"Cost: {cost} credits ({self.remaining_credits()} remaining)"
        )

    def __repr__(self):
        return f"FantasyTeam({self.team_name!r}, {self.owner!r}, players={len(self.players)})"
