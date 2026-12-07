# Demo day: my three minutes (Session 16)

Run everything from the repository. A terminal and a browser, no slides.

## Before I sit down

- [ ] `.venv` active, `pip install -r requirements.txt` done
- [ ] Final match in place: `data/matches/match_13.json`
- [ ] Server already running: `uvicorn dugout.api:app` and http://127.0.0.1:8000/docs open
- [ ] `docs/demo_team.json` open, ready to paste
- [ ] Terminal font large enough to read from the back
- [ ] The rule I name in beat 4: **a fifty earns 16, not 16 + 8**

## Beat 1: register a team (30 s)

/docs → `POST /teams` → Try it out → paste `docs/demo_team.json` → Execute.

Say: "201, and the id comes back, team 1. If I post it again I get 409, and an illegal team
gets 400 with the rule named."

## Beat 2: score the final (45 s)

```
python score.py data/matches/match_13.json
```

Say: "Points for every player in the final, from my engine, and my team's total at the
bottom." (Match 13: Faisal Akram tops it with 116; Ali XI scores 147, all from my vice-captain
Sahibzada Farhan, 98 x 1.5. I finish 4th on 1,558.) Then the league:

```
python -m dugout.report
```

or `GET /teams/1/points` in /docs: `matches_played` is now 13.

If my total differs from the instructor's: say so, and trace it to a rule. Don't quietly
adopt the other number.

## Beat 3: my twist, auto-pick (60 s)

/docs → `GET /autopick` → Execute.

Say: "It scores every player with the same engine, ranks them by points per credit, and
walks down the list greedily. It takes each player who still fits the role limits, the
franchise limit and the budget, until it has eleven. `rule_problems` is empty because the
league's own `check_rules()` judged it. Over thirteen matches it scored 3,063 against my
1,558. It leaves 15 credits unspent: greedy buys value, not the most points. And it is
picked from the same matches it is scored on, so it is hindsight, not a forecast."

Then `GET /teams/1/suggest`: "1,505 points left on the table."

## Beat 4: the tests (30 s)

```
pytest -q tests
```

Say: "122 green. One rule they protect: a fifty earns 16, not 16 plus 8.
`check_tests.py` changes that 16 to 20 and ten tests go red, including
`test_fifty_earns_sixteen_and_not_twenty_four`."

## The one question: answers in my own words

| If asked | Answer |
|---|---|
| Why `how='left'` in the report? | 127 players played last season and only 78 are in this year's pool. A left join keeps the 49 without credits; an inner join would claim the season had 78 players. |
| Why −2 here and not for a bowler? | Rules sheet: a duck costs a batter 2 points; bowlers are exempt. `is_duck` checks `role != "BOWL"`. |
| What is this fixture for? | It builds a legal team once, so several tests share the setup, and each test gets a fresh one so one cannot spoil the next. |
| Why `points -= 2` written as a number? | It is the duck penalty. `check_tests.py` looks for exactly that line to break it, which proves a test guards the rule. |
| Why does auto-pick leave credits? | It takes the best value first, and the cheapest good players run out of places before the money runs out. |
| Why is `MAX_FROM_ONE_FRANCHISE` in `rules.py`? | It sits next to the one rule that uses it. |
| Why does `test_api.py` use a temporary file and random names? | The API saves teams. Without that, a second run would start with the first run's teams and hit 409s. |
| Where did AI help? | `AI_NOTES.md`, one line per use, with what was checked afterwards. |

## If something breaks live

Say what I expected, show the test that covers it, and move on.
