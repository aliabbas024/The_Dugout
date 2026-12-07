# Session 14: prompts I wrote and will reuse

Every prompt has the five parts: Goal, Context, Task, Constraints, Output. Anything in
`<paste ...>` gets the real text pasted in, never a summary.

## 1. Warm-up (no context)

> In Dugout, how many bonus points does a batter get for a fifty?

With no context the tool can only guess from other fantasy apps (+8, +10, or the 50 and 30
bonuses added together). With the rules sheet pasted in, the answer is +16, highest bonus
only. That difference is the lesson. **To do live:** ask it in your own tool and write down
both answers.

## 2. Write me a test: milestone bonus (Lab 14, Part 1)

Used for `tests/test_scoring_ai.py`.

```
Goal: I am writing pytest tests for a fantasy cricket scorer.
Context: Python 3.11+, pytest only, no new libraries.
Here is my function:
<paste batting_points, highest_bonus and RUNS_BONUS from dugout/points.py>
Here are the scoring rules it must follow:
  1 point per run off the bat; +1 per four; +2 per six.
  Milestones, highest bonus only: 30 runs +8, 50 runs +16, 100 runs +32.
  A duck (out for 0 having faced a ball) costs 2, but not for a player whose role is BOWL.
The tests can use a make_card(runs, dismissed=False) fixture that builds a tally card.
Task: Write 4 tests for the milestone bonus: 29, 30, 50 and 100 runs, all singles.
Constraints: Use my function and my names exactly as they are. Do not rewrite it.
If my rules contradict what you know about cricket, follow my rules.
Mark anything you are guessing with a # GUESS comment.
Output: One test function per case. Above each, a comment naming the rule.
```

Expected numbers, worked out before running: 29, 38, 66, 132.

## 3. Write me a test: the API (Lab 14, Part 4)

```
Goal: I am writing pytest tests for my FastAPI app with TestClient.
Context: <paste the POST /teams route and the TeamIn model from dugout/api.py>
<paste the legal_body and franchise_heavy_body fixtures from tests/conftest.py>
The app saves teams to api.TEAMS_JSON, and a team name can only be registered once (409).
Task: Three tests: 201 for a legal team, 400 for the franchise-heavy team, 404 for P999 in the team.
Constraints: pytest and TestClient only. Assert on the team id my own POST returns, never on
how many teams exist. A second run of the suite must still pass.
Before you write any code, list what you still need to know about my project.
Output: One test per status code, each checking the code AND why it was refused.
```

## 4. Give me a scaffold, not a solution: the twist (Lab 14, Part 4)

```
I am building Auto-pick: the best legal XI under 100 credits, by points per credit.
My project already has:
  points.py   score_match(match, roles) -> player name -> {"total": ...}; team_season_points
  rules.py    one function per league rule; MAX_FROM_ONE_FRANCHISE = 7
  constants.py TEAM_SIZE = 11, MAX_CREDITS = 100, ROLE_LIMITS = {"WK": (1, 2), "BAT": (3, 5), "AR": (1, 3), "BOWL": (3, 5)}
  models.py   FantasyTeam with add_player, set_captain, check_rules, to_dict
Do not write the bodies. Give me:
  - the function names and their arguments
  - one sentence per function saying what it returns
  - the order to write them in
  - anything in my rules that makes this harder than it looks
Then stop and wait. I will write the bodies myself.
```

What to argue with in the plan: a greedy pick can paint itself into a corner (it fills the
batters and then cannot afford three bowlers, or has no keeper). So every pick must also
check that the role minimums can still be met with the places left, and that the cheapest
possible fill still fits the budget. That check is `fits()` in `dugout/twist.py`.

## 5. Explain this error

```
This test fails. The function is below, then the full traceback.
Explain the cause before suggesting any fix.
<paste the function>
<paste the last 5-10 lines of the traceback, including the assert line>
I expected <what you expected>, and I got <what you got>.
```

## 6. Fix a prompt (Session 14 slides, "Your turn: fix a prompt")

Lazy, as typed:

> write tests for my cricket app

Aimed:

```
Goal: I am proving the league rules of my fantasy cricket project with pytest.
Context: <paste check_franchise_limit and MAX_FROM_ONE_FRANCHISE from dugout/rules.py>
<paste the franchise_heavy_team fixture>
Task: One test that an XI with eight players from one franchise is refused.
Constraints: pytest.raises(InvalidTeamError) on team.validate(); no new libraries.
Explain the change in two sentences before the code.
Output: One test function named after the rule, with a docstring quoting the rule.
```

Patterns used: pasted context, "explain before the code", "name it after the rule".

## 7. The prompt that writes prompts

```
Here is a prompt I am about to use: "write a short story about a cricket match"
Do not write the story. Instead:
  1. Tell me what is missing from it.
  2. Ask me the 6 questions you would need answered to write something good.
```

## 8. Scorecard: lazy prompt vs aimed prompt, in three tools (to fill in live)

My subject: <your course, job or city>. **To do live:** run the lazy and aimed prompts in
three tools and fill in the table.

| Ask of each output | Lazy, tool 1 | Lazy, tool 2 | Lazy, tool 3 | Aimed, tool 1 | Aimed, tool 2 | Aimed, tool 3 |
|---|---|---|---|---|---|---|
| Could it have been written about anything, anywhere? | | | | | | |
| Clichés in the first fifty words | | | | | | |
| A specific person in it? | | | | | | |
| Did it obey the length? | | | | | | |
| Would you read the next paragraph? | | | | | | |

## What never goes into the box

API keys, passwords, tokens; classmates' teams or anyone's personal details; anything an
employer calls confidential; login details. Treat the box as a public place.
