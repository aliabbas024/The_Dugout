"""Business logic for the API, kept free of FastAPI so it can be tested on its own."""

from .constants import MAX_CREDITS, VALID_ROLES
from .errors import DuplicateTeamError, PlayerNotFoundError, TeamNotFoundError


class TeamRegistry:
    """Holds registered teams in memory. IDs start at 1 and count up."""

    def __init__(self):
        self._teams = {}
        self._next_id = 1

    def __len__(self):
        return len(self._teams)

    def add(self, team):
        """Register a team. Raises InvalidTeamError (rules) or DuplicateTeamError (same name).

        Unique team name is a rule I added for Deliverable 1: the same team cannot be
        registered twice by posting it again.
        """
        team.validate()
        name = team.team_name.strip().lower()
        for existing in self._teams.values():
            if existing.team_name.strip().lower() == name:
                raise DuplicateTeamError(f"A team named '{team.team_name}' is already registered")
        team_id = self._next_id
        self._teams[team_id] = team
        self._next_id += 1
        return team_id

    def get(self, team_id):
        try:
            return self._teams[team_id]
        except KeyError:
            raise TeamNotFoundError(f"Team {team_id} does not exist") from None

    def all(self):
        return dict(self._teams)


def find_player(players_by_id, player_id):
    try:
        return players_by_id[player_id]
    except KeyError:
        raise PlayerNotFoundError(f"Player {player_id} not found") from None


def filter_players(players_by_id, role=None, franchise=None):
    """Optional filters; role and franchise are matched case-insensitively."""
    found = list(players_by_id.values())
    if role is not None:
        role = role.strip().upper()
        if role not in VALID_ROLES:
            raise ValueError(f"Unknown role '{role}'. Use one of: {', '.join(VALID_ROLES)}")
        found = [p for p in found if p.role == role]
    if franchise is not None:
        wanted = franchise.strip().lower()
        found = [p for p in found if p.franchise.lower() == wanted]
    return found


def franchise_summary(players_by_id):
    """Per franchise: player count, per-role counts and total credits."""
    summary = {}
    for player in players_by_id.values():
        row = summary.setdefault(
            player.franchise,
            {"players": 0, "roles": {role: 0 for role in VALID_ROLES}, "total_credits": 0.0},
        )
        row["players"] += 1
        row["roles"][player.role] += 1
        row["total_credits"] = round(row["total_credits"] + player.credits, 1)
    return summary


def sorted_players(players_by_id, order="desc", limit=None):
    if order not in ("asc", "desc"):
        raise ValueError("order must be 'asc' or 'desc'")
    ranked = sorted(
        players_by_id.values(), key=lambda p: (p.credits, p.name), reverse=(order == "desc")
    )
    return ranked[:limit] if limit else ranked


def credits_report(team):
    return {
        "team_name": team.team_name,
        "credits_used": team.total_credits(),
        "credits_remaining": team.remaining_credits(),
        "credit_limit": MAX_CREDITS,
    }


def league_table(teams, reverse=False):
    """Teams sorted by cost (cheapest first unless reverse=True)."""
    return sorted(teams, key=lambda t: t.total_credits(), reverse=reverse)
