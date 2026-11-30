"""Shared set-up for tests that use the API module.

Gives the API an empty registry and a temporary teams file (so tests never touch
data/teams.json), then registers the three good teams through the real POST function:
team 1 is Ayesha's Lahore Lions, team 2 Bilal's Gully Strikers, team 3 Hira's Model Town XI.
"""

import json
import tempfile
from pathlib import Path

from ali_dugout import api, services
from ali_dugout.loader import DATA_DIR

_TEMP = tempfile.TemporaryDirectory()


def good_entries():
    with open(DATA_DIR / "good_teams.json", encoding="utf-8") as f:
        return json.load(f)


def fresh_api():
    """Reset the API to a known state and return the module."""
    api.REGISTRY = services.TeamRegistry()
    api.TEAMS_JSON = Path(_TEMP.name) / "teams.json"
    if api.TEAMS_JSON.exists():
        api.TEAMS_JSON.unlink()
    for entry in good_entries():
        api.register_team(api.TeamIn.model_validate(entry))
    return api
