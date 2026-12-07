# Dugout

Dugout is a fantasy cricket league built on real, ball-by-ball PSL 2026 data, written for
Advanced Python for AI (LiveX Nano Degree, Batch 3) by Ali. It runs our class league: you
pick eleven players under 100 credits, register the team through a web API that refuses
illegal teams with a clear reason, and the points engine scores every ball of the season.
You can also read last season's report, see the class leaderboard, and ask the API to
auto-pick the best-value legal XI.

## Setup

Python 3.11 or newer. From a terminal, in an empty folder:

```
git clone https://github.com/aliabbas024/The_Dugout.git
cd The_Dugout
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

If PowerShell refuses to run `activate`, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, answer Y, and activate again.
Every path in the code is relative to the repository, so nothing needs editing.

## Run it

```
uvicorn dugout.api:app --reload
```

The terminal ends with `Uvicorn running on http://127.0.0.1:8000`. Open
http://127.0.0.1:8000/docs and you should see the Dugout Fantasy League API with every
endpoint listed. `GET /health` answers
`{"status": "ok", "players": 142, "teams": 0, "matches_released": 13, ...}`.

Without the server:

```
python score.py                 # my team's season match by match, and the class table
python -m dugout.report         # last season's report (writes report.csv) and the leaderboard
```

`python score.py` ends with the class table:

```
The class, after the matches released so far:
  1. Bilal      Gully Strikers       2172.5
  2. Zainab     Qalandar Fans        1845.5
  3. Usman      Bowling Machine      1524.0
  ...
```

## The API

Register a team first (`POST /teams` in /docs, body below), then:

```
GET /players?role=BOWL
```

```json
{
  "count": 58,
  "players": [
    {"player_id": "P013", "name": "Akif Javed", "role": "BOWL", "franchise": "Hyderabad Kingsmen", "credits": 9.0},
    {"player_id": "P014", "name": "Asif Mehmood", "role": "BOWL", "franchise": "Hyderabad Kingsmen", "credits": 7.5},
    "... 56 more"
  ]
}
```

```
GET /teams/1/points
```

```json
{
  "team_id": 1,
  "team_name": "Ali XI",
  "owner": "Ali",
  "matches_played": 13,
  "total_points": 1558.0,
  "per_match": [284.0, 66.0, 0.0, 81.0, -2.0, 308.0, 241.5, 0.0, 79.0, 180.5, 100.0, 73.0, 147.0],
  "players": [
    {"player_id": "P027", "name": "Faheem Ashraf", "played": false, "base": 0, "multiplier": 2.0, "points": 0.0},
    {"player_id": "P072", "name": "Sahibzada Farhan", "played": true, "base": 98, "multiplier": 1.5, "points": 147.0},
    "... the other nine picks in the last match"
  ]
}
```

The body that registered team 1 (`POST /teams` answers 201 with `"team_id": 1`):

```json
{
  "team_name": "Ali XI",
  "owner": "Ali",
  "player_ids": ["P027", "P072", "P056", "P091", "P108", "P054", "P042", "P065", "P066", "P045", "P068"],
  "captain": "P027",
  "vice_captain": "P072"
}
```

Errors are never a 500. An unknown player or team id is 404, a team that breaks a rule is
400 and names every broken rule, the same team name twice is 409, and a body of the wrong
shape is 422.

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | status, player count, team count, matches released |
| GET | `/players?role=&franchise=&max_credits=` | the pool; every filter optional, `role` can repeat |
| GET | `/players/sorted?order=desc&limit=5` | players ordered by credits |
| GET | `/players/{player_id}` | one player, 404 if unknown |
| GET | `/franchises` | player count, role mix and credits per franchise |
| GET | `/teams` | every registered team |
| GET | `/teams/{team_id}` | one team with players and credits; 404 if unknown |
| GET | `/teams/{team_id}/credits` | credits used and left |
| GET | `/teams/{team_id}/points` | season total, match by match, last match pick by pick |
| GET | `/autopick` | **the twist**: the best legal XI under 100 credits |
| GET | `/teams/{team_id}/suggest` | **the twist** next to a registered team, and the points it missed |
| POST | `/teams` | register a team: 201, or 400 / 404 / 409 / 422 |

Registered teams are saved to `data/teams.json` (created by the server, not committed), so
they survive a restart.

## Tests

```
pytest -q tests
```

122 should pass. 34 of them are the Week 4 pytest tests in `test_scoring.py`,
`test_team_rules.py`, `test_json.py`, `test_api.py`, `test_twist.py` and
`test_scoring_ai.py`; the rest are my earlier unittest tests, which pytest also runs.
`python check_tests.py` then breaks four rules one at a time (the fifty bonus, the duck
penalty, the franchise limit, the captain multiplier) and reports
`4 of 4 breaks were caught by your tests.`

The course's other self-checks still pass: `python check_points.py` (42 right, 0 wrong) and
`python check_report.py` (every column matches, and the leaderboard is the official one).

## The twist

**Auto-pick** (`dugout/twist.py`) returns the best legal XI that 100 credits can buy. It
scores every player over the released matches with the same engine as the leaderboard,
ranks everyone by points per credit, then walks down that list greedily, taking each
player who still fits: the role limits, at most 7 from one franchise, the budget, and enough
places left to meet every role minimum. It stops at eleven, and the two highest scorers
become captain and vice-captain. The league's own `check_rules()` confirms the result is
legal. See it with:

```
GET /autopick
```

```json
{
  "method": "greedy by points per credit, under the league rules",
  "matches_used": 13,
  "captain": "Sahibzada Farhan",
  "vice_captain": "Hasan Ali",
  "credits_used": 85.0,
  "credits_left": 15.0,
  "expected_points": 3063.0,
  "rule_problems": [],
  "players": ["... eleven players with their season points and points per credit"]
}
```

`GET /teams/1/suggest` puts it next to my own team: `"your_points": 1558.0,
"suggested_points": 3063.0, "points_left_on_the_table": 1505.0`.

Two honest limits. Greedy buys value, not the most points it could afford, so it leaves 15
credits unspent. And it is scored on the same matches it picked from: it says who would have
been the best buy so far, not a forecast of the next match.

## Data

Ball-by-ball match data from [Cricsheet](https://cricsheet.org), used under their terms.
Player credits and the class teams come from the course data packs.

| File | What it is |
|---|---|
| `data/players.csv` | this season's pool, 142 players with roles, franchises and credits |
| `data/matches/match_01..13.json` | this season, all thirteen matches including the final (match 13). Each file is byte-for-byte the Cricsheet original; match 13 is Cricsheet 1527565, PSL 2026 match 14, Rawalpindiz v Multan Sultans |
| `data/practice/match_13_practice.json` | an **invented** practice final (made by `scripts/make_practice_match.py`), not the real match 13; nothing reads it unless you pass it to `score.py`. It proved the code and tests work with a 13th match |
| `data/deliveries.csv` | last season, every ball (7,672 rows), for the report |
| `data/class_teams.csv`, `data/my_team.csv` | the seven class teams, and mine |
| `data/good_teams.json`, `data/bad_teams.json` | three legal teams, six illegal ones |
| `data/reference_report.csv`, `data/leaderboard_after_match12.csv`, `data/expected_points.csv`, `data/worked_*.csv` | the course's answer keys |

## Known gaps

The course repo's match 13 was not in the Week 4 files I had, so I took the next match in
the course's sequence straight from Cricsheet (the course files 1-12 are byte-identical to
Cricsheet's). If the course releases a different match 13, replace the file: everything
reads whatever is in `data/matches/`, and the tests that check the published
after-match-12 numbers load matches 1-12 by name, so they stay green.

## Project layout

```
dugout/              the package
  constants.py         team size, budget, role limits
  errors.py            DugoutError and friends
  models.py            Player, FantasyTeam, League, find_player
  rules.py             one function per league rule
  loader.py            CSV / JSON loading and saving
  matches.py           match file helpers, load_season
  services.py          team registry and query helpers for the API
  api.py               the FastAPI app
  tally.py             given by the course: one NumPy card per player per match
  points.py            the scoring rules and the points engine
  season.py            last season's questions (python -m dugout.season)
  report.py            the season report and the class leaderboard
  twist.py             Week 4: auto-pick
  main.py              older command-line demo (python -m dugout.main)
ali_dugout/          the package's old name; each module points at its dugout twin
tests/               pytest and unittest tests (conftest.py is the course's fixtures)
check_points.py, check_report.py, check_tests.py, score.py    course scripts
main.py, match_report.py, call_api.py                          Weeks 1-2 scripts
docs/                rules sheet, demo script
AI_NOTES.md          where AI was used, and what I changed
class_exercises/     practice code that is not part of Dugout
scripts/             lab steps and the old placeholder-data generator
```

Scoring rules and the seven Session 10 decisions are in
[docs/fantasy_rules.md](docs/fantasy_rules.md).
