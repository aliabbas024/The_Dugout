"""Match JSON helpers (sessions 3.1 and 3.2): load a match, walk every ball, score a batter."""

import json
from pathlib import Path

from .errors import DataLoadError

MATCH_DIR = Path(__file__).resolve().parent.parent / "data" / "matches"


def match_path(number):
    return MATCH_DIR / f"match_{number}.json"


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


def extra_deliveries(match, legal_balls=240):
    return count_deliveries(match) - legal_balls
