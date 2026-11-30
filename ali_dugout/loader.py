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


def _first_column(row, *names):
    """The value of the first column that exists in this row ('' if none of them do)."""
    for name in names:
        if name in row and row[name] is not None:
            return row[name].strip()
    return ""


def team_row_to_dict(row):
    """One teams-CSV row as the dict FantasyTeam.from_dict expects.

    Two layouts are accepted, so the course files and my own files both load:
        mine:    team_name, owner, player_ids, captain_id, vice_captain_id
        course:  team_name, owner, captain, vice_captain, players
    player ids are separated by ';' inside one column.
    """
    if "team_name" not in row or "owner" not in row:
        raise KeyError("team_name" if "team_name" not in row else "owner")
    if "player_ids" not in row and "players" not in row:
        raise KeyError("players")
    ids = _first_column(row, "player_ids", "players")
    return {
        "team_name": row["team_name"].strip(),
        "owner": row["owner"].strip(),
        "player_ids": [pid.strip() for pid in ids.split(";") if pid.strip()],
        "captain_id": _first_column(row, "captain_id", "captain") or None,
        "vice_captain_id": _first_column(row, "vice_captain_id", "vice_captain") or None,
    }


def team_from_row(row, players_by_id):
    """One FantasyTeam from one teams-CSV row (Session 3). An unknown id raises
    PlayerNotFoundError, which names the id."""
    return FantasyTeam.from_dict(team_row_to_dict(row), players_by_id)


def read_team_rows(path):
    """The raw rows of a teams CSV file, without building any teams (Session 5).

    Build each team from its row inside its own try, so one bad row cannot stop the rest.
    """
    try:
        with open(path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        raise DataLoadError(f"Team file not found: {path}") from None


def load_teams_csv(path, players_by_id):
    """Every team in a teams CSV file (either layout, see team_row_to_dict).

    Teams are built, not validated: an illegal team still loads, so it can be
    reported on (rules) or scored (points) by whoever asks.
    """
    teams = []
    try:
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                teams.append(team_from_row(row, players_by_id))
    except FileNotFoundError:
        raise DataLoadError(f"Team file not found: {path}") from None
    except KeyError as missing:
        raise DataLoadError(f"Team file is missing column {missing}") from None
    return teams


# The Week 3 check scripts and score.py call these two names.
load_teams = load_teams_csv


def load_team(path, players_by_id):
    """The first team in a teams CSV file, or None if the file holds no teams."""
    teams = load_teams_csv(path, players_by_id)
    return teams[0] if teams else None


def save_team_json(team, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(team.to_dict(), f, indent=2)


def save_teams_json(path, teams):
    """Write a list of teams to a JSON file (Session 6). Only IDs are saved: names and
    credits already live in players.csv, so there is one copy of each fact."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump([team.to_dict() for team in teams], f, indent=2)


def load_team_json(path, players_by_id):
    try:
        with open(path, encoding="utf-8") as f:
            return FantasyTeam.from_dict(json.load(f), players_by_id)
    except FileNotFoundError:
        raise DataLoadError(f"Team file not found: {path}") from None
    except json.JSONDecodeError as err:
        raise DataLoadError(f"{path} is not valid JSON: {err}") from None


def read_team_entries(path):
    """The raw team dicts in a JSON file, without building any teams.

    Use this when one bad entry must not stop the good ones: build each team in its own try.
    """
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise DataLoadError(f"Team file not found: {path}") from None
    except json.JSONDecodeError as err:
        raise DataLoadError(f"{path} is not valid JSON: {err}") from None


def load_teams_json(path, players_by_id):
    """A json file holding a list of team dicts (good_teams.json / bad_teams.json)."""
    return [FantasyTeam.from_dict(item, players_by_id) for item in read_team_entries(path)]
