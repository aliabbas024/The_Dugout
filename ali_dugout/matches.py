"""Match JSON helpers (Session 6): load a match, walk every ball, score a batter, summarise a match."""

import json
from pathlib import Path

from .errors import DataLoadError

MATCH_DIR = Path(__file__).resolve().parent.parent / "data" / "matches"


def match_path(number):
    """Path of a released match file. The course names them match_01.json ... match_12.json."""
    return MATCH_DIR / f"match_{number:02d}.json"


def released_match_paths(folder=MATCH_DIR):
    """Every match file in the folder, oldest first (match_01, match_02, ...)."""
    return sorted(Path(folder).glob("match_*.json"))


def load_season(folder=MATCH_DIR):
    """Every released match, loaded, oldest first."""
    return [load_match(path) for path in released_match_paths(folder)]


def load_match(path):
    """Read one match file and return it as a dict."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise DataLoadError(f"Match file not found: {path}") from None
    except json.JSONDecodeError as err:
        raise DataLoadError(f"{path} is not valid JSON: {err}") from None


def deliveries(match):
    """Generator: yields (batting_team, over_number, delivery) for every ball, in order.

    Three nested loops (innings -> overs -> deliveries); `yield` hands back one ball at a time.
    """
    for innings in match.get("innings", []):
        team = innings["team"]
        for over in innings.get("overs", []):
            for delivery in over["deliveries"]:
                yield team, over["over"], delivery


def is_ball_faced(delivery, count_noballs=False):
    """True if the ball counts as 'faced' by the batter.

    As taught in class: wides and no-balls are extras that go to the team score, so they are
    not counted. NOTE: official cricket scoring does count a no-ball as faced; set
    count_noballs=True for that behaviour.
    """
    extras = delivery.get("extras", {})
    if "wides" in extras:
        return False
    if "noballs" in extras and not count_noballs:
        return False
    return True


def batter_runs(match, batter):
    """Runs scored off the bat by one batter across the whole match (extras excluded)."""
    runs = 0
    for _team, _over, delivery in deliveries(match):
        if delivery["batter"] != batter:
            continue
        runs += delivery["runs"]["batter"]
    return runs


def batter_card(match, batter):
    """Runs, balls faced, fours and sixes for one batter."""
    runs = balls = fours = sixes = 0
    for _team, _over, delivery in deliveries(match):
        if delivery["batter"] != batter:
            continue
        off_bat = delivery["runs"]["batter"]
        runs += off_bat
        if is_ball_faced(delivery):
            balls += 1
        if off_bat == 4:
            fours += 1
        elif off_bat == 6:
            sixes += 1
    return {"batter": batter, "runs": runs, "balls": balls, "fours": fours, "sixes": sixes}


def count_deliveries(match):
    """Total balls bowled including wides/no-balls. A clean 20-over match has 240."""
    return sum(1 for _ in deliveries(match))


def extra_deliveries(match):
    """Wides and no-balls: the deliveries that had to be bowled again.

    Counted directly rather than as count_deliveries - 240, because a real match can be
    shortened by rain or end early, and then 240 is the wrong number to subtract.
    """
    return sum(1 for _team, _over, d in deliveries(match) if not is_ball_faced(d))


# --- Session 6, step 4: the scorecard -----------------------------------------------------------


def innings_runs(match):
    """batting team -> total runs, extras included (a team's score does count its extras)."""
    totals = {}
    for team, _over, delivery in deliveries(match):
        totals[team] = totals.get(team, 0) + delivery["runs"]["total"]
    return totals


def top_scorers(match, how_many=3):
    """The leading run-scorers as (name, runs), highest first. Runs off the bat only."""
    runs = {}
    for _team, _over, delivery in deliveries(match):
        batter = delivery["batter"]
        runs[batter] = runs.get(batter, 0) + delivery["runs"]["batter"]
    ranked = sorted(runs.items(), key=lambda pair: pair[1], reverse=True)
    return ranked[:how_many]


def match_summary(match):
    """The headline facts of a match as plain values. A no-result has no winner or margin."""
    info = match["info"]
    outcome = info.get("outcome", {})
    by = outcome.get("by", {})
    if "runs" in by:
        margin = f"by {by['runs']} runs"
    elif "wickets" in by:
        margin = f"by {by['wickets']} wickets"
    else:
        margin = ""
    return {
        "date": info["dates"][0],
        "teams": info["teams"],
        "venue": info["venue"],
        "winner": outcome.get("winner", outcome.get("result", "no result")),
        "margin": margin,
    }


# --- Session 6, try it yourself -----------------------------------------------------------------

# Dismissals that count as the bowler's wicket. A run out is nobody's wicket.
BOWLER_WICKET_KINDS = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}


def bowler_card(match, bowler):
    """Wickets, runs conceded and legal balls bowled for one bowler.

    Byes and leg byes are not charged to the bowler; wides and no-balls are.
    """
    wickets = 0
    conceded = 0
    balls = 0
    for _team, _over, delivery in deliveries(match):
        if delivery["bowler"] != bowler:
            continue
        extras = delivery.get("extras", {})
        conceded += delivery["runs"]["batter"] + extras.get("wides", 0) + extras.get("noballs", 0)
        if is_ball_faced(delivery):
            balls += 1
        for wicket in delivery.get("wickets", []):
            if wicket["kind"] in BOWLER_WICKET_KINDS:
                wickets += 1
    return {"wickets": wickets, "conceded": conceded, "balls": balls}


def dot_balls(match):
    """Deliveries from which nothing at all was scored (a leg bye is not a dot)."""
    return sum(1 for _t, _o, d in deliveries(match) if d["runs"]["total"] == 0)


def wides(match):
    """Deliveries that were wides."""
    return sum(1 for _t, _o, d in deliveries(match) if "wides" in d.get("extras", {}))


def most_expensive_over(match):
    """(runs, batting team, over number counted from 1, bowler) of the costliest over."""
    overs = {}
    for team, over, delivery in deliveries(match):
        key = (team, over)
        runs, _bowler = overs.get(key, (0, delivery["bowler"]))
        overs[key] = (runs + delivery["runs"]["total"], delivery["bowler"])
    (team, over), (runs, bowler) = max(overs.items(), key=lambda item: item[1][0])
    return runs, team, over + 1, bowler
