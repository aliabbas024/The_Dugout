"""Loading player pool and teams from csv / json files (sessions 2.1, 4.1)."""

import csv
import json
from pathlib import Path

from .errors import DataLoadError
from .models import FantasyTeam, Player

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_players(path=None):
    """Return {player_id: Player}. A dict makes lookup instant; a list would scan all 142."""
    path = Path(path) if path else DATA_DIR / "players.csv"
    players = {}
    try:
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                player = Player.from_row(row)
                players[player.player_id] = player
    except FileNotFoundError:
        raise DataLoadError(f"Player file not found: {path}") from None
    return players


def load_teams_csv(path, players_by_id):
    """Teams from csv. player_ids are separated by ';' inside one column."""
    teams = []
    try:
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                data = {
                    "team_name": row["team_name"].strip(),
                    "owner": row["owner"].strip(),
                    "player_ids": [pid.strip() for pid in row["player_ids"].split(";") if pid.strip()],
                    "captain_id": row.get("captain_id", "").strip() or None,
                    "vice_captain_id": row.get("vice_captain_id", "").strip() or None,
                }
                teams.append(FantasyTeam.from_dict(data, players_by_id))
    except FileNotFoundError:
        raise DataLoadError(f"Team file not found: {path}") from None
    except KeyError as missing:
        raise DataLoadError(f"Team file is missing column {missing}") from None
    return teams


def save_team_json(team, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(team.to_dict(), f, indent=2)


def load_team_json(path, players_by_id):
    try:
        with open(path, encoding="utf-8") as f:
            return FantasyTeam.from_dict(json.load(f), players_by_id)
    except FileNotFoundError:
        raise DataLoadError(f"Team file not found: {path}") from None
    except json.JSONDecodeError as err:
        raise DataLoadError(f"{path} is not valid JSON: {err}") from None


def load_teams_json(path, players_by_id):
    """A json file holding a list of team dicts (good_teams.json / bad_teams.json)."""
    try:
        with open(path, encoding="utf-8") as f:
            items = json.load(f)
    except FileNotFoundError:
        raise DataLoadError(f"Team file not found: {path}") from None
    except json.JSONDecodeError as err:
        raise DataLoadError(f"{path} is not valid JSON: {err}") from None
    return [FantasyTeam.from_dict(item, players_by_id) for item in items]
