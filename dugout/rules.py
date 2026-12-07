"""League rules. One function per rule; each takes a team and returns a list of error strings
(an empty list means the rule passes). Nothing here raises, so every problem can be reported at once.

Deliverable 1 rules written by me (beyond the four from class):
    check_no_duplicates (B1), check_captain_vice_distinct, check_captains_in_team,
    and the registry-level unique team name rule in services.py.
"""

from collections import Counter

from .constants import (
    MAX_CREDITS,
    ROLE_LIMITS,
    TEAM_SIZE,
)

# The rules sheet's franchise limit. It lives here, next to the one rule that uses it.
MAX_FROM_ONE_FRANCHISE = 7


def check_player_count(team):
    count = len(team.players)
    if count != TEAM_SIZE:
        return [f"Team must have exactly {TEAM_SIZE} players, found {count}"]
    return []


def check_budget(team):
    total = team.total_credits()
    if total > MAX_CREDITS:
        return [f"Team costs {total} credits, the limit is {MAX_CREDITS}"]
    return []


def check_franchise_limit(team):
    errors = []
    for franchise, count in sorted(team.franchise_counts().items()):
        if count > MAX_FROM_ONE_FRANCHISE:
            errors.append(
                f"{count} players from {franchise}, the limit is {MAX_FROM_ONE_FRANCHISE} per franchise"
            )
    return errors


def check_roles(team):
    errors = []
    counts = team.count_by_role()
    for role, (low, high) in ROLE_LIMITS.items():
        found = counts.get(role, 0)
        if found < low or found > high:
            errors.append(f"{role} count is {found}, must be between {low} and {high}")
    return errors


def check_captains(team):
    errors = []
    if team.captain is None:
        errors.append("Captain is not set")
    if team.vice_captain is None:
        errors.append("Vice-captain is not set")
    return errors


# --- rules I added for Deliverable 1 ---------------------------------------------------------


def check_no_duplicates(team):
    """Deliverable 1, B1: the same player may not be picked twice.

    One message per repeated player, naming them.
    """
    picked = Counter(player.player_id for player in team.players)
    names = {player.player_id: player.name for player in team.players}
    return [
        f"{names[pid]} ({pid}) is picked {times} times"
        for pid, times in sorted(picked.items())
        if times > 1
    ]


# The name this rule had before Deliverable 1 gave it one.
check_duplicate_players = check_no_duplicates


def check_captain_vice_distinct(team):
    if team.captain is not None and team.captain is team.vice_captain:
        return ["Captain and vice-captain must be different players"]
    if (
        team.captain is not None
        and team.vice_captain is not None
        and team.captain.player_id == team.vice_captain.player_id
    ):
        return ["Captain and vice-captain must be different players"]
    return []


def check_captains_in_team(team):
    errors = []
    member_ids = {player.player_id for player in team.players}
    for label, player in (("Captain", team.captain), ("Vice-captain", team.vice_captain)):
        if player is not None and player.player_id not in member_ids:
            errors.append(f"{label} {player.name} ({player.player_id}) is not one of the team's players")
    return errors


# name -> function, so callers (and tests) can see which rule fired
RULES = {
    "player_count": check_player_count,
    "budget": check_budget,
    "franchise_limit": check_franchise_limit,
    "roles": check_roles,
    "captains": check_captains,
    "duplicate_players": check_no_duplicates,
    "captain_vice_distinct": check_captain_vice_distinct,
    "captains_in_team": check_captains_in_team,
}


def run_all_rules(team):
    """Return every problem found, across all rules."""
    errors = []
    for rule in RULES.values():
        errors.extend(rule(team))
    return errors


def broken_rule_names(team):
    """Names of the rules this team breaks, e.g. {'budget', 'roles'}."""
    return {name for name, rule in RULES.items() if rule(team)}
