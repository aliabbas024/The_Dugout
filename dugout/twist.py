"""My Week 4 twist: Auto-pick, the best legal XI that 100 credits can buy.

The method is greedy, and deliberately so:

    1. score every player over the released matches with the Session 10 engine;
    2. rank everyone by points per credit (most value first);
    3. walk down that list, taking each player who still fits: the role maximum,
       the franchise limit, the budget, and enough slots left to meet every role
       minimum;
    4. stop at eleven; the two highest scorers become captain and vice-captain.

It is not the optimal XI. Buying value rather than raw points usually leaves some
credits unspent, and that is the honest weakness of a greedy method. It is legal
(the league's own check_rules() is the judge), and it is explainable in fifteen
seconds.

Served by GET /autopick and GET /teams/{team_id}/suggest in api.py.
"""

from .constants import MAX_CREDITS, ROLE_LIMITS, TEAM_SIZE
from .models import FantasyTeam
from .points import score_match, team_season_points
from .rules import MAX_FROM_ONE_FRANCHISE


def season_points_by_player(players, matches, roles):
    """player_id -> fantasy points over every match, before any captain multiplier.

    Match files name players, the pool is keyed by id, so the name is the bridge.
    A player who never appeared scores 0.
    """
    by_name = {}
    for match in matches:
        for name, card in score_match(match, roles).items():
            by_name[name] = by_name.get(name, 0) + card["total"]
    return {pid: by_name.get(player.name, 0) for pid, player in players.items()}


def value_ranking(players, points):
    """Every player, best points per credit first; ties go to the bigger scorer."""
    return sorted(
        players.values(),
        key=lambda p: (points[p.player_id] / p.credits, points[p.player_id]),
        reverse=True,
    )


def roles_still_needed(picks):
    """How many more players the role minimums still demand."""
    counts = {role: 0 for role in ROLE_LIMITS}
    for player in picks:
        counts[player.role] += 1
    return sum(max(0, low - counts[role]) for role, (low, _) in ROLE_LIMITS.items())


def cheapest_fill(players, picks, slots):
    """The fewest credits that could fill `slots` more places from players not yet picked."""
    taken = {p.player_id for p in picks}
    prices = sorted(p.credits for p in players.values() if p.player_id not in taken)
    return sum(prices[:slots])


def fits(player, picks, players):
    """True if adding this player keeps the XI legal and still completable."""
    after = picks + [player]
    slots_left = TEAM_SIZE - len(after)
    role_max = ROLE_LIMITS[player.role][1]
    spent = sum(p.credits for p in after)
    return (
        sum(p.role == player.role for p in after) <= role_max
        and sum(p.franchise == player.franchise for p in after) <= MAX_FROM_ONE_FRANCHISE
        and roles_still_needed(after) <= slots_left
        and spent + cheapest_fill(players, after, slots_left) <= MAX_CREDITS
    )


def greedy_xi(players, points):
    """Walk the value ranking and keep every player who fits, until there are eleven."""
    picks = []
    for player in value_ranking(players, points):
        if len(picks) == TEAM_SIZE:
            break
        if fits(player, picks, players):
            picks.append(player)
    return picks


def build_team(picks, points):
    """A FantasyTeam of the picks, with the two biggest scorers as captain and vice."""
    team = FantasyTeam("Auto-pick XI", "Dugout")
    for player in picks:
        team.add_player(player)
    captain, vice = sorted(picks, key=lambda p: points[p.player_id], reverse=True)[:2]
    team.set_captain(captain, vice)
    return team


def best_legal_xi(players, matches, roles):
    """The twist's answer, as plain values ready for JSON."""
    points = season_points_by_player(players, matches, roles)
    team = build_team(greedy_xi(players, points), points)
    return {
        "method": "greedy by points per credit, under the league rules",
        "matches_used": len(matches),
        "players": [
            {**p.to_dict(), "season_points": points[p.player_id],
             "points_per_credit": round(points[p.player_id] / p.credits, 2)}
            for p in team.players
        ],
        "captain": team.captain.name,
        "vice_captain": team.vice_captain.name,
        "credits_used": team.total_credits(),
        "credits_left": team.remaining_credits(),
        "expected_points": team_season_points(team, matches, roles)["total"],
        "rule_problems": team.check_rules(),
        "team": team.to_dict(),
    }
