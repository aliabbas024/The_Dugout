# AI notes

Where AI was used in this project, and what was checked or changed afterwards. Tool for
every line: Claude (Claude Code, Anthropic), working in this repository.

| What | Tool | What I changed or checked afterwards |
| --- | --- | --- |
| Moved the code from `ali_dugout/` into `dugout/`, the name the course scripts use; `ali_dugout/` now only points at it | Claude | Checked that `check_points.py`, `check_report.py` and every older test still pass |
| Wrote the duck penalty as `points -= 2` and put `MAX_FROM_ONE_FRANCHISE = 7` in `rules.py` | Claude | Same rules as before; written this way so `check_tests.py` can find and break them. Scores unchanged (42/42) |
| Bodies of the 9 tests in `tests/test_scoring.py` | Claude | Worked every expected number out from the rules sheet first (e.g. a four and a six = 10 + 1 + 2 = 13) |
| Bodies of the 7 tests in `tests/test_team_rules.py` | Claude | The franchise test checks there is exactly one problem and that it names Karachi Kings and the limit of 7 |
| Bodies of the 4 tests in `tests/test_json.py` | Claude | Captain compared by `player_id`, not by object |
| Bodies of the 7 tests in `tests/test_api.py` | Claude | Saved teams go to a temporary file and each POST uses a fresh team name, so a second run cannot fail with a 409 or leave `data/teams.json` behind |
| Four milestone tests through `batting_points` in `tests/test_scoring_ai.py` (Lab 14 exercise) | Claude | Ran the four questions: 29 → 29, 30 → 38, 50 → 66, 100 → 132 match the rules sheet, and the fifty test fails when the bonus is broken |
| Auto-pick in `dugout/twist.py` (greedy by points per credit) | Claude | The result is judged by the league's own `check_rules()`; it leaves 15 credits unspent, which is stated in the README rather than hidden |
| `GET /autopick` and `GET /teams/{team_id}/suggest` in `api.py` | Claude | 404 for an unknown team, the same as the other team endpoints |
| 3 tests in `tests/test_twist.py` | Claude | The suggested XI is rebuilt from its saved ids and scored again, so the test does not trust the twist's own numbers |
| `score.py` now reads every match file and takes one match file as an argument (for the final) | Claude | Both modes run: the whole season, and `python score.py data/matches/match_12.json` |
| README written from `README_TEMPLATE.md` | Claude | The API responses and outputs in it were copied from a real server and terminal run, not typed |
| Demo script in `docs/DEMO_SCRIPT.md` | Claude | I still have to rehearse it with the server running |
| Earlier weeks: much of Deliverables 1-3 (models, rules, API, points engine, report) was also written with Claude | Claude | Every check script passes; I am going through it so I can explain any line |

The brief's condition still applies: I must be able to explain every line I submit, including
the lines above, so I go through each of these files before submitting.
