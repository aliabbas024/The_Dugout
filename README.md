# Dugout – Fantasy Cricket League

Advanced Python for AI, LiveX Nano Degree Batch 3 (B-3). Ali.

A fantasy cricket league built on real PSL 2026 data. Pick 11 players, stay inside the rules
(Week 1), register your team through a web API that refuses illegal teams with a clear
message (Week 2), and score every ball of the season with NumPy and report on last season
with pandas (Week 3).

Match data from [Cricsheet](https://cricsheet.org), free to use.

## Project layout

```
ali_dugout/            the Dugout package
  constants.py         league limits (11 players, 100 credits, 7 per franchise, role limits)
  errors.py            custom exceptions (DugoutError and friends)
  models.py            Player, FantasyTeam, League and find_player
  rules.py             one function per rule + run_all_rules
  loader.py            csv / json loading and saving (my layout and the course layout)
  matches.py           match JSON helpers: load_match, deliveries, batter_card, match_summary ...
  services.py          team registry and query helpers used by the API
  api.py               FastAPI app (incl. GET /teams/{id}/points)
  main.py              older command-line demo (python -m ali_dugout.main)
  tally.py             Week 3, given by the course: one NumPy card per player per match
  points.py            Week 3, Sessions 9-10: the scoring rules and the points engine
  season.py            Week 3, Session 11: six questions of last season (+ three of my own)
  report.py            Week 3, Session 12: season report and class leaderboard
main.py                Deliverables 1-2: pool, rule checks, my team, league table, bad teams
match_report.py        a scorecard from one match file (Session 6)
call_api.py            calls the running API the way another program would (Session 8)
my_bad_teams.md        Deliverable 2 B2: my two illegal teams and the API's replies
check_points.py        course self-check, Sessions 9-10 (42 checks)
check_report.py        course self-check, Session 12 (report + leaderboard)
score.py               course script: my team's season and the class table
data/                  the data packs (see below); data/placeholder/ = my old generated data
docs/fantasy_rules.md  scoring rules and the seven edge-case decisions from Session 10
tests/                 unit tests
scripts/labs/          lab steps and "Try it yourself" tasks that use Dugout (see its README)
scripts/               generate_data.py (writes placeholder data into data/placeholder/ only)
class_exercises/       practice code that is NOT part of Dugout (Weeks 1-3 warm-ups and drills)
```

The three course scripts are the course's own, with one change: they import `ali_dugout`
(this repo's package name) instead of `dugout`.

## Setup (from a fresh clone)

```
git clone <this repository> dugout
cd dugout
python -m venv .venv
.venv\Scripts\activate          # Windows      (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python main.py                   # Deliverables 1-2 report, no server needed
uvicorn ali_dugout.api:app       # the API, then open http://127.0.0.1:8000/docs
```

If PowerShell refuses to run `activate`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
once, answer Y, and activate again. Every path in the code is relative to the repository, so
nothing needs editing on a new machine.

## Deliverable 1: the models (`python main.py`)

`main.py` prints the player pool, checks every team in `data/sample_teams.csv`, shows my own
XI, ranks every team in a `League`, and finally refuses the six bad teams (Deliverable 2).

- **B1** `rules.check_no_duplicates`: one message per repeated player, naming them. It runs
  inside `check_rules`.
- **B2** two test teams at the end of `sample_teams.csv`: *Double Booked* (Sana) picks Hunain
  Shah twice; *No Gloves* (Omar) has no wicket-keeper.
- **B3** my XI from `data/my_team.csv` with the credits left.
- **B4** the league table, cheapest first (`python main.py --reverse` for most expensive
  first; `python main.py data/my_team.csv` names the team file).

```
Summary: 2 legal, 6 illegal out of 8 teams
...
=== My team ===

Team Ali XI by Ali:
  Faheem Ashraf (Islamabad United, AR, 9.5 cr)
  ...
Total credits: 99.0
Captain: Faheem Ashraf, Vice-captain: Sahibzada Farhan
Credits left: 1.0
LEGAL

=== Dugout League: league table, cheapest first ===
Ten Men           Fatima       84.5   ILLEGAL
Bowling Machine   Usman        87.5   ILLEGAL
Gully Strikers    Bilal        97.5   LEGAL
No Gloves         Omar         97.5   ILLEGAL
Qalandar Fans     Zainab       98.5   ILLEGAL
Ali XI            Ali          99.0   LEGAL
Double Booked     Sana         99.5   ILLEGAL
Lahore Lions      Ayesha      100.0   LEGAL
Big Spenders      Hamza       112.0   ILLEGAL
...
6 of 6 teams refused
```

The pool shows 142 players (WK 15, BAT 47, AR 22, BOWL 58), and the six class teams give the
class results: Lahore Lions and Gully Strikers legal, the other four illegal.

## Deliverable 2: the API

Start it with `uvicorn ali_dugout.api:app --reload` and open `/docs`. With the server running,
`python call_api.py` in a second terminal posts the three good teams (201, ids 1-3) and the six
bad ones (five 400s naming the rule, and 404 for Ghost Player's P999).

- **Part A:** the five required endpoints, with the status codes in the table below.
- **B1**, my own endpoints: `GET /franchises`, `GET /players/sorted`, `GET /teams/{id}/credits`
  (and `GET /teams/{id}/points` from Week 3).
- **B2:** [my_bad_teams.md](my_bad_teams.md), two illegal teams of my own with the exact replies.
- **B3:** the `/docs` screenshot, taken from a fresh clone and submitted with the link.
- **B4:** the setup section above.

`python match_report.py 3` (or a file path) prints a scorecard for one match.

## Deliverable 3: what gets run (all from the repo root)

```
python check_points.py          # 42 right, 0 wrong, 0 not written yet
python check_report.py          # every column matches; all seven owners match
python -m ali_dugout.season     # the six answers from Lab 11 section 2.3
python -m ali_dugout.report     # prints both tables and writes report.csv (no index column)
python score.py                 # my team (data/my_team.csv) and the class table
uvicorn ali_dugout.api:app --reload     # then /docs -> GET /teams/{id}/points
```

| Session 11 question | Answer |
|---|---|
| Most sixes | Hassan Nawaz, 28 |
| Most dot balls | Shaheen Shah Afridi, 114 |
| Highest scoring ground (per match) | Rawalpindi, 364.2 |
| Run rate: powerplay / middle / death | 9.14 / 8.36 / 10.97 |
| Fastest scorer (200+ balls) | Hassan Nawaz, 163.52 |
| Most wickets (no run outs) | Shaheen Shah Afridi, 19 |

My own questions (in `season.py`): who scores fastest against Lahore Qalandars, who is most
expensive in the death overs, and whether teams bat faster setting a target or chasing.

## Run the older command-line demo

```
python -m ali_dugout.main
python -m ali_dugout.main --reverse                                # most expensive team first
python -m ali_dugout.main --match 7 --batter "Sahibzada Farhan"    # batting card from a match
```

## Start the API server

```
uvicorn ali_dugout.api:app --reload
```

Then open **http://127.0.0.1:8000/docs**. The server starts with no teams. Every team
registered with `POST /teams` is saved to `data/teams.json` (not committed) and read back at
start-up, so it survives a restart. Register the three teams in `data/good_teams.json` (or run
`python call_api.py`) and team 1 is Ayesha's Lahore Lions, 1359.5 points after 12 matches.

To pre-load a file at start-up instead, set `DUGOUT_TEAMS` first, for example
`$env:DUGOUT_TEAMS="data/good_teams.json"` in PowerShell. Illegal teams in that file are
skipped one by one and listed under `skipped_at_startup` in `/health`.

### Endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | status, player count, team count, matches released |
| GET | `/players?role=&franchise=&max_credits=` | list players; filters are optional and case-insensitive, `role` can repeat (`?role=BAT&role=AR`) |
| GET | `/players/sorted?order=desc&limit=5` | players ordered by credits |
| GET | `/players/{player_id}` | one player (`p089` works too), 404 if unknown |
| GET | `/franchises` | player count, role mix and total credits per franchise |
| GET | `/teams` | all registered teams |
| GET | `/teams/{team_id}` | one team with its players, captains, credits used and left; 404 if unknown |
| GET | `/teams/{team_id}/credits` | credits used and remaining |
| GET | `/teams/{team_id}/points` | **Week 3:** total_points, per_match, matches_played and the last match pick by pick; 404 if unknown |
| POST | `/teams` | register a team (201). Unknown player id → 404; illegal team → 400 with every problem listed; same name twice → 409; wrong shape → 422 |

Example body for `POST /teams` (the shape of `data/good_teams.json`; `captain_id` and
`vice_captain_id` are accepted too):

```json
{
  "team_name": "My XI",
  "owner": "Ali",
  "player_ids": ["P027", "P072", "..."],
  "captain": "P027",
  "vice_captain": "P072"
}
```

Errors never come back as 500: an unknown player or team id is 404, a rule violation 400
(the reply lists every problem and names the rule each one belongs to), a duplicate team
name 409, and a body of the wrong shape 422.

## League rules

- exactly 11 players, at most 100 credits, at most 7 from one franchise
- roles: WK 1–2, BAT 3–5, AR 1–3, BOWL 3–5
- captain and vice-captain must both be set

Rules I added: no player picked twice (Deliverable 1, B1), captain and vice-captain must be
different people, both must be in the team, and a team name can only be registered once (409).

Scoring rules and the seven Session 10 decisions are in [docs/fantasy_rules.md](docs/fantasy_rules.md).

## Data

| File | What it is |
|---|---|
| `players.csv` | this season's pool, 142 players |
| `matches/match_01..12.json` | this season, the twelve matches released so far |
| `deliveries.csv` | **last** season, every ball, 7,672 rows |
| `worked_innings.csv`, `worked_spells.csv` (+ `_key`) | Session 9 worked examples |
| `expected_points.csv` | every player's points in matches 5-9 |
| `reference_report.csv`, `leaderboard_after_match12.csv` | Session 12 answer keys |
| `class_teams.csv` | the seven class teams; `my_team.csv` is mine (Ali XI) |
| `sample_teams.csv` | the six Week 1 teams plus my two test teams (Double Booked, No Gloves) |
| `good_teams.json`, `bad_teams.json`, `bad_teams.csv` | three legal teams; six illegal ones in two formats |

`bad_teams.json` holds six illegal teams, each breaking a **different** rule: Over the Moon
(budget), Twelfth Man (12 players), Three Gloves (3 keepers), Pindi Boys (8 from one
franchise), Absent Skipper (captain not in the team) and Ghost Player (unknown player id).

My Week 1-2 generated placeholder data is kept in `data/placeholder/`.

## Tests

```
python -m unittest discover tests
```

The HTTP-level API tests need `httpx` (in requirements.txt) and are skipped without it. The
same Deliverable 2 checks also run by calling the route functions directly, so they are
covered either way. The API tests use a temporary teams file, never `data/teams.json`.

## Scoring note

`is_ball_faced` follows the class definition: wides **and** no-balls are not counted as balls
faced. Official scoring does count a no-ball as faced – call `is_ball_faced(d, count_noballs=True)`
for that.
