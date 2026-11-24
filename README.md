# Dugout – Fantasy Cricket League

Advanced Python for AI (B-3) project: a fantasy cricket league built on PSL data.
Pick 11 players, stay inside the rules, register your team through a web API.

> **Data note:** `data/players.csv` and `data/matches/*.json` in this repo are **placeholder
> files in the same format** as the course data (made by `scripts/generate_data.py`).
> Drop the instructor's real files into the same paths and everything keeps working.

## Project layout

```
ali_dugout/
  constants.py   league limits (11 players, 100 credits, 7 per franchise, role limits)
  errors.py      custom exceptions (DugoutError and friends)
  models.py      Player and FantasyTeam classes
  rules.py       one function per rule + run_all_rules
  loader.py      csv / json loading and saving
  matches.py     match JSON helpers: load_match, deliveries, batter_card ...
  services.py    team registry and query helpers used by the API
  api.py         FastAPI app
  main.py        command-line demo
data/            players.csv, sample_teams.csv, good_teams.json, bad_teams.json, matches/
tests/           unit tests
scripts/         generate_data.py
```

## Setup

```
python -m venv .venv
.venv\Scripts\activate          # Windows      (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```

## Run the command-line demo

```
python -m ali_dugout.main
python -m ali_dugout.main --reverse                          # most expensive team first
python -m ali_dugout.main --match 2 --batter "KK Batter 1"   # batting card from a match
```

## Start the API server

```
uvicorn ali_dugout.api:app --reload
```

Then open **http://127.0.0.1:8000/docs** – the Swagger page lists every endpoint and has a
"Try it out" button. Three legal teams are registered at start-up from `data/good_teams.json`.
To start with a different file: `set DUGOUT_TEAMS=data\bad_teams.json` (Windows) before running –
illegal teams are skipped and listed under `skipped_at_startup` in `/health`.

### Endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | status, player count, team count |
| GET | `/players?role=&franchise=` | list players, optional case-insensitive filters |
| GET | `/players/sorted?order=desc&limit=5` | **new:** players ordered by credits |
| GET | `/players/{player_id}` | one player, 404 if unknown |
| GET | `/franchises` | **new:** player count, role mix and total credits per franchise |
| GET | `/teams` | all registered teams |
| GET | `/teams/{team_id}` | one team, 404 if unknown |
| GET | `/teams/{team_id}/credits` | **new:** credits used and remaining |
| POST | `/teams` | register a team (201). Illegal team → 400 with every problem listed; same name twice → 409 |

Example body for `POST /teams` (copy a team from `data/good_teams.json`, change the name):

```json
{
  "team_name": "My XI",
  "owner": "Ali",
  "player_ids": ["P001", "P003", "..."],
  "captain_id": "P003",
  "vice_captain_id": "P001"
}
```

Errors never come back as 500: unknown IDs are 404, rule violations 400, duplicates 409,
missing fields 422.

## League rules

- exactly 11 players, at most 100 credits, at most 7 from one franchise
- roles: WK 1–2, BAT 3–5, AR 1–3, BOWL 3–5
- captain and vice-captain must both be set

Rules I added for Deliverable 1: no duplicate players, captain and vice-captain must be
different people, both must be in the team, and a team name can only be registered once.

## Invalid test teams

`data/bad_teams.json` holds two invented illegal teams that break **different** rules:

- **Over The Moon** – costs 106 credits (budget rule)
- **No Keeper XI** – has no wicketkeeper (role rule)

`data/sample_teams.csv` has 6 teams (2 legal, 4 illegal: over budget, 8 from one franchise,
no keeper, a player listed twice). `python -m ali_dugout.main` prints the verdict for each.

## Tests

```
python -m unittest discover tests
```

API tests need `httpx` (`pip install httpx`) and are skipped without it.

## Scoring note

`is_ball_faced` follows the class definition: wides **and** no-balls are not counted as balls
faced. Official scoring does count a no-ball as faced – call `is_ball_faced(d, count_noballs=True)`
for that.
