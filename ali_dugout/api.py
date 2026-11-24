"""FastAPI app for the Dugout fantasy league (session 4.1 + Deliverable 2).

Run from the repo root:
    uvicorn ali_dugout.api:app --reload
then open http://127.0.0.1:8000/docs

Every route handles its own errors, so a bad request gets a clear 4xx message and never a 500.
"""

import os
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from . import services
from .errors import (
    DataLoadError,
    DuplicateTeamError,
    InvalidTeamError,
    PlayerNotFoundError,
    TeamNotFoundError,
)
from .loader import DATA_DIR, load_players, load_teams_json
from .models import FantasyTeam

app = FastAPI(title="Dugout Fantasy League API", version="2.0")

# --- start-up data ---------------------------------------------------------------------------
PLAYERS = load_players()
REGISTRY = services.TeamRegistry()

# Pre-register the legal sample teams. Set DUGOUT_TEAMS=data/bad_teams.json to try illegal ones:
# they are skipped (not crashed on) and reported by /health.
SEED_FILE = Path(os.environ.get("DUGOUT_TEAMS", DATA_DIR / "good_teams.json"))
SKIPPED_AT_STARTUP: List[str] = []
try:
    for _team in load_teams_json(SEED_FILE, PLAYERS):
        try:
            REGISTRY.add(_team)
        except (InvalidTeamError, DuplicateTeamError) as err:
            SKIPPED_AT_STARTUP.append(f"{_team.team_name}: {err}")
except (DataLoadError, PlayerNotFoundError) as err:
    SKIPPED_AT_STARTUP.append(f"seed file problem: {err}")


class TeamIn(BaseModel):
    """Body of POST /teams. Pydantic returns 422 before our code runs if a field is missing/wrong."""

    team_name: str = Field(min_length=1)
    owner: str = Field(min_length=1)
    player_ids: List[str]
    captain_id: str
    vice_captain_id: str


def team_view(team_id, team):
    return {
        "team_id": team_id,
        **team.to_dict(),
        "credits_used": team.total_credits(),
        "credits_remaining": team.remaining_credits(),
        "roles": team.count_by_role(),
    }


# --- health & players ------------------------------------------------------------------------


@app.get("/health")
def health():
    return {
        "status": "ok",
        "players": len(PLAYERS),
        "teams": len(REGISTRY),
        "skipped_at_startup": SKIPPED_AT_STARTUP,
    }


@app.get("/players")
def list_players(role: Optional[str] = None, franchise: Optional[str] = None):
    try:
        found = services.filter_players(PLAYERS, role=role, franchise=franchise)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    return {"count": len(found), "players": [p.to_dict() for p in found]}


# NOTE: declared BEFORE /players/{player_id}, otherwise "sorted" would be read as a player ID.
@app.get("/players/sorted")
def players_sorted_by_credits(order: str = "desc", limit: Optional[int] = None):
    """New endpoint 2: players ordered by credits (order=asc|desc, optional limit)."""
    if limit is not None and limit < 1:
        raise HTTPException(status_code=400, detail="limit must be 1 or more")
    try:
        ranked = services.sorted_players(PLAYERS, order=order, limit=limit)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    return {"order": order, "count": len(ranked), "players": [p.to_dict() for p in ranked]}


@app.get("/players/{player_id}")
def get_player(player_id: str):
    try:
        return services.find_player(PLAYERS, player_id).to_dict()
    except PlayerNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))


@app.get("/franchises")
def franchises():
    """New endpoint 1: player counts, role mix and total credits for every franchise."""
    return services.franchise_summary(PLAYERS)


# --- teams -----------------------------------------------------------------------------------


@app.get("/teams")
def list_teams():
    return {
        "count": len(REGISTRY),
        "teams": [team_view(tid, t) for tid, t in REGISTRY.all().items()],
    }


@app.get("/teams/{team_id}")
def get_team(team_id: int):
    try:
        return team_view(team_id, REGISTRY.get(team_id))
    except TeamNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))


@app.get("/teams/{team_id}/credits")
def team_credits(team_id: int):
    """New endpoint 3: credits used and remaining for one registered team."""
    try:
        return services.credits_report(REGISTRY.get(team_id))
    except TeamNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))


@app.post("/teams", status_code=201)
def register_team(body: TeamIn):
    """Register a team. Unknown players -> 400, rule violations -> 400 listing every problem,
    same team name twice -> 409."""
    try:
        team = FantasyTeam.from_dict(body.model_dump(), PLAYERS)
        team_id = REGISTRY.add(team)
    except PlayerNotFoundError as err:
        raise HTTPException(status_code=400, detail=str(err))
    except InvalidTeamError as err:
        raise HTTPException(
            status_code=400,
            detail={"message": "Team breaks the league rules", "problems": err.problems},
        )
    except DuplicateTeamError as err:
        raise HTTPException(status_code=409, detail=str(err))
    return team_view(team_id, team)
