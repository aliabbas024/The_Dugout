"""FastAPI app for the Dugout fantasy league (Sessions 7-8, Deliverables 2, 3 and 4).

Run from the repo root:
    uvicorn dugout.api:app --reload
then open http://127.0.0.1:8000/docs

Every route handles its own errors, so a bad request gets a clear 4xx message and never a 500:
    unknown player or team id -> 404, a team that breaks a rule -> 400,
    a team name already registered -> 409, a body of the wrong shape -> 422 (Pydantic).

Registered teams are saved to data/teams.json after every POST and read back at start-up,
so they survive a restart. That file is produced by the server and is not committed.
"""

import os
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from . import services
from .errors import (
    DataLoadError,
    DuplicateTeamError,
    InvalidTeamError,
    PlayerNotFoundError,
    TeamNotFoundError,
)
from .loader import DATA_DIR, load_players, read_team_entries, save_teams_json
from .matches import load_season
from .models import FantasyTeam
from .points import team_season_points
from .rules import RULES
from .tally import player_roles
from .twist import best_legal_xi

app = FastAPI(
    title="Dugout Fantasy League API",
    version="4.0",
    description="Browse the PSL 2026 player pool, register a fantasy team, see its points.",
)

# --- start-up data ---------------------------------------------------------------------------
# Loaded once when the server starts, not on every request.
PLAYERS = load_players()
ROLES = player_roles(PLAYERS)
SEASON = load_season()
REGISTRY = services.TeamRegistry()

# Where registered teams are kept between restarts. DUGOUT_TEAMS_FILE lets the tests use a
# temporary file instead of the real one.
TEAMS_JSON = Path(os.environ.get("DUGOUT_TEAMS_FILE", DATA_DIR / "teams.json"))
SKIPPED_AT_STARTUP: List[str] = []


def register_entries(entries, source):
    """Register raw team dicts one at a time, so one bad entry cannot stop the good ones."""
    for entry in entries:
        try:
            REGISTRY.add(FantasyTeam.from_dict(entry, PLAYERS))
        except (InvalidTeamError, DuplicateTeamError, PlayerNotFoundError, KeyError) as err:
            name = entry.get("team_name", "?") if isinstance(entry, dict) else "?"
            SKIPPED_AT_STARTUP.append(f"{source}: {name}: {err}")


def load_saved_teams():
    """Teams registered before the last restart. No file yet simply means no teams yet."""
    if not TEAMS_JSON.exists():
        return
    try:
        register_entries(read_team_entries(TEAMS_JSON), TEAMS_JSON.name)
    except DataLoadError as err:
        SKIPPED_AT_STARTUP.append(f"{TEAMS_JSON.name}: {err}")


def save_registered_teams():
    save_teams_json(TEAMS_JSON, list(REGISTRY.all().values()))


load_saved_teams()

# Optional demo seed: DUGOUT_TEAMS=data/good_teams.json registers those teams at start-up;
# DUGOUT_TEAMS=data/bad_teams.json shows illegal ones being skipped (listed in /health).
if os.environ.get("DUGOUT_TEAMS"):
    SEED_FILE = Path(os.environ["DUGOUT_TEAMS"])
    try:
        register_entries(read_team_entries(SEED_FILE), SEED_FILE.name)
    except DataLoadError as err:
        SKIPPED_AT_STARTUP.append(f"seed file problem: {err}")


class TeamIn(BaseModel):
    """Body of POST /teams. Pydantic returns 422 before our code runs if a field is missing/wrong.

    The captains may be sent as captain / vice_captain (the course files, good_teams.json)
    or as captain_id / vice_captain_id (my own files): both are accepted.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "team_name": "Ali XI",
                "owner": "Ali",
                "player_ids": ["P027", "P072", "P056", "P091", "P108", "P054",
                               "P042", "P065", "P066", "P045", "P068"],
                "captain": "P027",
                "vice_captain": "P072",
            }
        }
    )

    team_name: str = Field(min_length=1, max_length=40)
    owner: str = Field(min_length=1, max_length=40)
    # Fifty ids is not a team anybody picked: refuse it as the wrong shape (422), not a rule (400).
    player_ids: List[str] = Field(min_length=1, max_length=15)
    captain_id: str = Field(validation_alias=AliasChoices("captain", "captain_id"))
    vice_captain_id: str = Field(validation_alias=AliasChoices("vice_captain", "vice_captain_id"))


def team_view(team_id, team):
    """One registered team as plain values: ids, names, credits used and left, role counts."""
    return {
        "team_id": team_id,
        **team.to_dict(),
        "captain": team.captain.name if team.captain else None,
        "vice_captain": team.vice_captain.name if team.vice_captain else None,
        "players": [player.to_dict() for player in team.players],
        "credits_used": team.total_credits(),
        "credits_left": team.remaining_credits(),
        "credits_remaining": team.remaining_credits(),
        "roles": team.count_by_role(),
    }


def broken_rules(team):
    """Every broken rule as {"rule": name, "message": text}, one object per problem."""
    return [
        {"rule": name, "message": message}
        for name, rule in RULES.items()
        for message in rule(team)
    ]


# Declared so /docs lists the 404 these routes send for an unknown id.
NOT_FOUND = {404: {"description": "No team is registered with that id"}}


# --- health & players ------------------------------------------------------------------------


@app.get("/health")
def health():
    """Say that the server is up. The first thing to check when nothing works."""
    return {
        "status": "ok",
        "players": len(PLAYERS),
        "teams": len(REGISTRY),
        "matches_released": len(SEASON),
        "skipped_at_startup": SKIPPED_AT_STARTUP,
    }


@app.get("/players")
def list_players(
    role: Optional[List[str]] = Query(None, description="WK, BAT, AR or BOWL; repeat it for several"),
    franchise: Optional[str] = None,
    max_credits: Optional[float] = Query(None, ge=0, description="only players costing this or less"),
):
    """The player pool. Every filter is optional and case-insensitive:
    ?role=BOWL, ?role=BAT&role=AR, ?franchise=Karachi Kings, ?max_credits=7."""
    try:
        found = services.filter_players(
            PLAYERS, role=role, franchise=franchise, max_credits=max_credits
        )
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    return {"count": len(found), "players": [p.to_dict() for p in found]}


# NOTE: declared BEFORE /players/{player_id}, otherwise "sorted" would be read as a player ID.
@app.get("/players/sorted")
def players_sorted_by_credits(order: str = "desc", limit: Optional[int] = None):
    """Players ordered by credits (order=asc|desc, optional limit). My own endpoint."""
    if limit is not None and limit < 1:
        raise HTTPException(status_code=400, detail="limit must be 1 or more")
    try:
        ranked = services.sorted_players(PLAYERS, order=order, limit=limit)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    return {"order": order, "count": len(ranked), "players": [p.to_dict() for p in ranked]}


@app.get("/players/{player_id}", responses={404: {"description": "No player with that id"}})
def get_player(player_id: str):
    """One player by id (p089 works as well as P089), or 404 if there is no such player."""
    try:
        return services.find_player(PLAYERS, player_id).to_dict()
    except PlayerNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))


@app.get("/franchises")
def franchises():
    """Player count, role mix and total credits for every franchise. My own endpoint."""
    return services.franchise_summary(PLAYERS)


# --- teams -----------------------------------------------------------------------------------


@app.get("/teams")
def list_teams():
    """Every registered team, oldest first."""
    return {
        "count": len(REGISTRY),
        "teams": [team_view(tid, t) for tid, t in REGISTRY.all().items()],
    }


@app.get("/teams/{team_id}", responses=NOT_FOUND)
def get_team(team_id: int):
    """One registered team with its players and credits used and left, or 404."""
    try:
        return team_view(team_id, REGISTRY.get(team_id))
    except TeamNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))


@app.get("/teams/{team_id}/credits", responses=NOT_FOUND)
def team_credits(team_id: int):
    """Credits used and left for one registered team. My own endpoint."""
    try:
        return services.credits_report(REGISTRY.get(team_id))
    except TeamNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))


@app.get("/teams/{team_id}/points", responses=NOT_FOUND)
def team_points(team_id: int):
    """Deliverable 3: what a registered team has scored this season.

    The numbers come from team_season_points, the same function the class leaderboard
    uses, so the two can never disagree. players is the most recent match, pick by pick.
    """
    try:
        team = REGISTRY.get(team_id)
    except TeamNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))

    scored = team_season_points(team, SEASON, ROLES)
    last_match = scored["last_match"]
    return {
        "team_id": team_id,
        "team_name": team.team_name,
        "owner": team.owner,
        "matches_played": len(scored["per_match"]),
        "total_points": scored["total"],
        "per_match": scored["per_match"],
        "players": last_match["players"] if last_match else [],
    }


# --- Week 4 twist: auto-pick -----------------------------------------------------------------

_AUTOPICK = {}  # worked out on the first request, then reused: the season does not change


def autopick():
    """The auto-pick answer for the released matches (see dugout/twist.py)."""
    if not _AUTOPICK:
        _AUTOPICK.update(best_legal_xi(PLAYERS, SEASON, ROLES))
    return _AUTOPICK


@app.get("/autopick")
def get_autopick():
    """Deliverable 4 twist: the best legal XI under 100 credits, by points per credit.

    Greedy, so it buys value and may leave credits unspent; rule_problems is always empty.
    """
    return autopick()


@app.get("/teams/{team_id}/suggest", responses=NOT_FOUND)
def suggest_for_team(team_id: int):
    """The auto-pick XI next to a registered team, and the points the team left behind."""
    try:
        team = REGISTRY.get(team_id)
    except TeamNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))

    suggestion = autopick()
    yours = team_season_points(team, SEASON, ROLES)["total"]
    return {
        "team_id": team_id,
        "team_name": team.team_name,
        "your_points": yours,
        "suggested_points": suggestion["expected_points"],
        "points_left_on_the_table": round(suggestion["expected_points"] - yours, 1),
        "suggestion": suggestion,
    }


@app.post("/teams", status_code=201)
def register_team(body: TeamIn):
    """Register a fantasy team.

    201 and the new team id for a legal team, which is also saved to data/teams.json.
    404 if a player id does not exist. 400 naming every broken rule.
    409 if a team with that name is already registered. 422 for a body of the wrong shape.
    """
    # Two separate try blocks, because the two failures get different status codes.
    try:
        team = FantasyTeam.from_dict(body.model_dump(), PLAYERS)
    except PlayerNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))

    try:
        team_id = REGISTRY.add(team)
    except InvalidTeamError as err:
        raise HTTPException(
            status_code=400,
            detail={
                "message": f"{team.team_name} is not a legal team",
                "problems": err.problems,
                "rules": broken_rules(team),
            },
        )
    except DuplicateTeamError as err:
        raise HTTPException(status_code=409, detail=str(err))

    save_registered_teams()
    return team_view(team_id, team)
