"""Business logic for the API, kept free of FastAPI so it can be tested on its own."""

from .constants import MAX_CREDITS, VALID_ROLES
from .errors import DuplicateTeamError, TeamNotFoundError
from .models import find_player as models_find_player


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
    """Same lookup as models.find_player, but forgiving about case: p089 finds P089.

    The API uses this for GET /players/{id}, where being forgiving costs nothing. Team
    registration stays strict (models.find_player), because a team file should hold real IDs.
    """
    return models_find_player(players_by_id, player_id.strip().upper())


def filter_players(players_by_id, role=None, franchise=None, max_credits=None):
    """Optional filters, all combined with AND.

    role is one role or a list of roles (?role=BAT&role=AR), matched case-insensitively.
    franchise is matched case-insensitively. max_credits keeps players costing no more.
    """
    found = list(players_by_id.values())
    if role:
        wanted_roles = [role] if isinstance(role, str) else list(role)
        wanted_roles = {r.strip().upper() for r in wanted_roles}
        unknown = sorted(wanted_roles - set(VALID_ROLES))
        if unknown:
            raise ValueError(f"Unknown role '{unknown[0]}'. Use one of: {', '.join(VALID_ROLES)}")
        found = [p for p in found if p.role in wanted_roles]
    if franchise is not None:
        wanted = franchise.strip().lower()
        found = [p for p in found if p.franchise.lower() == wanted]
    if max_credits is not None:
        found = [p for p in found if p.credits <= max_credits]
    return found


def cheapest(players_by_id, role):
    """The cheapest player of one role (Lab 3, try it yourself). Ties go to the lowest ID."""
    candidates = filter_players(players_by_id, role=role)
    return min(candidates, key=lambda p: (p.credits, p.player_id))


def most_expensive(players_by_id, how_many=5):
    """The how_many most expensive players, most expensive first (Lab 3)."""
    return sorted(players_by_id.values(), key=lambda p: p.credits, reverse=True)[:how_many]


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
