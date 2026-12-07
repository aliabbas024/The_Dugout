"""Player, FantasyTeam and League classes, plus find_player (Sessions 1-6)."""

from .constants import MAX_CREDITS, VALID_ROLES
from .errors import DataLoadError, InvalidTeamError, PlayerNotFoundError
from . import rules


def find_player(players, player_id):
    """Return the Player with this id, or raise PlayerNotFoundError (Session 5).

    It lives here, not in loader.py, because loader.py imports models.py: putting it
    there and importing it back would be a circular import.
    """
    if player_id not in players:
        raise PlayerNotFoundError(player_id)
    return players[player_id]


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

    def is_bowler(self):
        """True for a specialist bowler (Lab 1, try it yourself)."""
        return self.role == "BOWL"

    def can_afford(self, budget):
        """True if this player costs no more than budget (Lab 1, try it yourself)."""
        return self.credits <= budget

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

    def count_by_franchise(self):
        """franchise name -> number of players from it (Session 4)."""
        counts = {}
        for player in self.players:
            counts[player.franchise] = counts.get(player.franchise, 0) + 1
        return counts

    # The name I used before the course named it; rules.py and the tests still call it.
    franchise_counts = count_by_franchise

    def most_expensive(self):
        """The player with the highest credits, or None for an empty team (Lab 2)."""
        return max(self.players, key=lambda player: player.credits, default=None)

    # --- rules -----------------------------------------------------------------------------

    def check_rules(self):
        """Every broken rule as a list of strings (empty list = legal team)."""
        return rules.run_all_rules(self)

    def validate(self):
        """Raise InvalidTeamError listing all problems if the team is illegal."""
        problems = self.check_rules()
        if problems:
            raise InvalidTeamError(problems, self.team_name)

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
            return find_player(players_by_id, player_id)

        team = cls(data["team_name"], data["owner"])
        for player_id in data["player_ids"]:
            team.add_player(lookup(player_id))
        # My files say captain_id; the Week 3 course files say captain. Accept both.
        captain_id = data.get("captain_id") or data.get("captain")
        vice_id = data.get("vice_captain_id") or data.get("vice_captain")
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


class League:
    """Every team in the league, one per owner (Session 4, Deliverable 1)."""

    def __init__(self, name):
        self.name = name
        self.teams = {}  # owner -> FantasyTeam

    def __len__(self):
        return len(self.teams)

    def add_team(self, team):
        """Add a team. A second team from the same owner replaces the first."""
        self.teams[team.owner] = team

    def find_team(self, owner):
        """The owner's team, or None if they have not entered one."""
        return self.teams.get(owner)

    def legal_teams(self):
        """The teams that break no rule."""
        return [team for team in self.teams.values() if not team.check_rules()]

    def rank_teams(self, reverse=False):
        """Teams by total credits: cheapest first, or most expensive first with reverse=True."""
        return sorted(self.teams.values(), key=lambda team: team.total_credits(), reverse=reverse)
