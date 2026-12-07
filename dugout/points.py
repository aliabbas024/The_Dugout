"""Fantasy scoring with NumPy (Sessions 9 and 10, Deliverable 3).

The frozen course rules:

    Batting   1 point per run off the bat
              +1 per four, +2 per six
              +8 at 30 runs, +16 at 50, +32 at 100 (the highest one only)
              -2 for a duck, unless the player's role is BOWL
    Bowling   25 per wicket (a run out is nobody's wicket)
              +8 for each wicket that was bowled or lbw
              +12 per maiden over
              +4 at 3 wickets, +8 at 4, +16 at 5 (the highest one only)
    Fielding  8 per catch, 12 per stumping, 6 per run out
    Captain   x 2        Vice-captain   x 1.5   (applied once, in team_match_points)

The seven edge cases agreed in Session 10 are written out in docs/fantasy_rules.md.
Five of them are handled in tally.py; the last two (no-result matches are scored, and
a player missing from players.csv counts as BAT) are in score_match below.

Check every function with:  python check_points.py
"""

import numpy as np

from .tally import match_arrays

# Bonus tables, biggest threshold first, so the first one reached is the highest earned.
RUNS_BONUS = [(100, 32), (50, 16), (30, 8)]
HAUL_BONUS = [(5, 16), (4, 8), (3, 4)]

POINTS_PER_RUN = 1
FOUR_BONUS = 1
SIX_BONUS = 2
DUCK_PENALTY = -2

POINTS_PER_WICKET = 25
BOWLED_OR_LBW_BONUS = 8
MAIDEN_POINTS = 12

CATCH_POINTS = 8
STUMPING_POINTS = 12
RUN_OUT_POINTS = 6

CAPTAIN_MULTIPLIER = 2.0
VICE_CAPTAIN_MULTIPLIER = 1.5

BALLS_PER_OVER = 6
DEFAULT_ROLE = "BAT"  # decision 7: a player not in players.csv is treated as a batter


# ---------------------------------------------------------------------------
# Session 9, part 1: four things an array can tell you
# ---------------------------------------------------------------------------

def total_runs(runs_off_bat):
    """Runs scored off the bat. Check: innings I1 gives 106."""
    return int(np.sum(runs_off_bat))


def count_boundaries(runs_off_bat, value):
    """How many balls went for exactly `value` off the bat. Check: I1 has 7 fours, 8 sixes."""
    return int((np.asarray(runs_off_bat) == value).sum())


def balls_faced(legal_ball):
    """Legal balls faced: wides and no-balls are 0 in legal_ball. Check: I1 gives 56, not 60."""
    return int(np.sum(legal_ball))


def strike_rate(runs_off_bat, legal_ball):
    """Runs per 100 balls faced, 2 decimals; 0.0 when no ball was faced. Check: I1 gives 189.29."""
    faced = balls_faced(legal_ball)
    if faced == 0:
        return 0.0
    return round(total_runs(runs_off_bat) / faced * 100, 2)


# ---------------------------------------------------------------------------
# Session 9, part 2: the batting rules
# ---------------------------------------------------------------------------

def highest_bonus(value, table):
    """The biggest bonus `value` has earned from a (threshold, bonus) table, or 0.

    The table is biggest first, so returning on the first threshold reached gives the
    highest bonus only: 50 collects 16 (not 24), 106 collects 32 (not 56).
    """
    for threshold, bonus in table:
        if value >= threshold:
            return bonus
    return 0


def is_duck(runs_off_bat, legal_ball, dismissed, role):
    """True only if all four hold: out, no runs off the bat, faced a ball, role is not BOWL.

    Check: I4 (RR Rossouw, BAT, out for 0 off 5) is True; I5 (AS Joseph, BOWL) is False.
    """
    return bool(
        dismissed
        and total_runs(runs_off_bat) == 0
        and balls_faced(legal_ball) > 0
        and role != "BOWL"
    )


def batting_points(card, role):
    """Batting points in one tally card, built only from the functions above.

    Check: the five worked innings give 161, 79, 47, -2 and 0.
    """
    runs = card["runs_off_bat"]
    legal = card["legal_ball"]
    scored = total_runs(runs)

    points = scored * POINTS_PER_RUN
    points += count_boundaries(runs, 4) * FOUR_BONUS
    points += count_boundaries(runs, 6) * SIX_BONUS
    points += highest_bonus(scored, RUNS_BONUS)
    if is_duck(runs, legal, card["dismissed"], role):
        points -= 2  # the duck penalty, DUCK_PENALTY above (report.py uses the constant)
    return points


# ---------------------------------------------------------------------------
# Session 9, part 3: the bowling rules
# ---------------------------------------------------------------------------

def overs_bowled(bowl_legal):
    """Overs as legal balls / 6, e.g. 22 balls -> 3.67. Check: spell S1 gives 4.0."""
    return round(int(np.sum(bowl_legal)) / BALLS_PER_OVER, 2)


def economy(conceded, bowl_legal):
    """Runs conceded per over, 2 decimals; 0.0 if no legal ball. Check: S1 4.5, S4 2.75."""
    legal_balls = int(np.sum(bowl_legal))
    if legal_balls == 0:
        return 0.0
    return round(int(np.sum(conceded)) / legal_balls * BALLS_PER_OVER, 2)


def maiden_overs(conceded, bowl_legal, bowl_over):
    """Overs with nothing conceded and at least six legal balls. Check: S4 (A Zampa) gives 1.

    A maiden is a fact about an over, so this groups the balls by over first: the one
    loop in Session 9, and it runs once per over rather than once per ball.
    """
    conceded = np.asarray(conceded)
    bowl_legal = np.asarray(bowl_legal)
    bowl_over = np.asarray(bowl_over)

    maidens = 0
    for over in np.unique(bowl_over):
        in_this_over = bowl_over == over
        if conceded[in_this_over].sum() == 0 and bowl_legal[in_this_over].sum() >= BALLS_PER_OVER:
            maidens += 1
    return maidens


def bowling_points(card):
    """Bowling points in one tally card. Check: the four spells give 108, 79, 87 and 70.

    wickets_credited already leaves run outs out (tally.py), so wickets are never
    counted again here.
    """
    wickets = card["wickets_credited"]
    maidens = maiden_overs(card["conceded"], card["bowl_legal"], card["bowl_over"])

    points = wickets * POINTS_PER_WICKET
    points += card["bowled_or_lbw"] * BOWLED_OR_LBW_BONUS
    points += maidens * MAIDEN_POINTS
    points += highest_bonus(wickets, HAUL_BONUS)
    return points


def fielding_points(card):
    """8 per catch, 12 per stumping, 6 per run out. Check: 2 catches + 1 run out gives 22."""
    return (
        card["catches"] * CATCH_POINTS
        + card["stumpings"] * STUMPING_POINTS
        + card["run_outs"] * RUN_OUT_POINTS
    )


def innings_worm(runs_off_bat):
    """The running total of an innings, ball by ball. Its last value equals total_runs."""
    return np.cumsum(runs_off_bat)


# ---------------------------------------------------------------------------
# Session 10: the points engine
# ---------------------------------------------------------------------------

def card_points(card, role):
    """Everything one player earned in one match, split by discipline.

    No captain multiplier here: a player is captain of a team, not of a match.
    Check: Shadab Khan in match 8 -> batting 98, bowling 87, fielding 8, total 193.
    """
    batting = batting_points(card, role)
    bowling = bowling_points(card)
    fielding = fielding_points(card)
    return {
        "batting": int(batting),
        "bowling": int(bowling),
        "fielding": int(fielding),
        "total": int(batting + bowling + fielding),
        "role": role,
    }


def score_match(match, roles):
    """Player name -> card_points dict, for everyone who appears in the match.

    Decision 6: a no-result match is scored on whatever was bowled (nothing is skipped).
    Decision 7: a player missing from the pool has no role, so they count as BAT.
    """
    cards = match_arrays(match)
    return {
        name: card_points(card, roles.get(name, DEFAULT_ROLE))
        for name, card in cards.items()
    }


def multiplier_for(player, team):
    """2.0 for the captain, 1.5 for the vice-captain, 1.0 for everyone else.

    Compared by player_id, not by object, so a team rebuilt from a file still matches.
    """
    if team.captain is not None and player.player_id == team.captain.player_id:
        return CAPTAIN_MULTIPLIER
    if team.vice_captain is not None and player.player_id == team.vice_captain.player_id:
        return VICE_CAPTAIN_MULTIPLIER
    return 1.0


def _team_points_from_scored(team, scored):
    """team_match_points, given a match that has already been scored.

    This is the one place the captain multiplier is applied.
    """
    rows = []
    for player in team.players:
        card = scored.get(player.name)
        base = card["total"] if card else 0
        multiplier = multiplier_for(player, team)
        rows.append({
            "player_id": player.player_id,
            "name": player.name,
            "played": card is not None,
            "base": base,
            "multiplier": multiplier,
            "points": float(base * multiplier),
        })
    return {"total": float(sum(row["points"] for row in rows)), "players": rows}


def team_match_points(team, match, roles):
    """What one fantasy team scored in one match.

    Every one of the team's players is listed, with 0 if they did not play, so the
    reader can see a pick was rested rather than lost.
    """
    return _team_points_from_scored(team, score_match(match, roles))


def team_season_points(team, matches, roles):
    """What one fantasy team scored across several matches, oldest first.

    Returns {"total": ..., "per_match": [...], "last_match": {...}}. last_match is the
    team_match_points breakdown for the most recent match (None if there are no
    matches), so the API can show who carried it without scoring anything twice.
    """
    per_match = []
    last_match = None
    for match in matches:
        last_match = team_match_points(team, match, roles)
        per_match.append(last_match["total"])
    return {
        "total": round(float(sum(per_match)), 1),
        "per_match": per_match,
        "last_match": last_match,
    }
