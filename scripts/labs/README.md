# Lab walkthroughs (Dugout)

The steps and "Try it yourself" tasks from the labs that use Dugout's own code and data.
Run them from the repo root:

```
python scripts/labs/session03_try_it.py
```

| Script | Lab | What it does |
|---|---|---|
| `session03_try_it.py` | Lab 3 | Cheapest player of each role, the five most expensive, and what P999 in my team does |
| `session04_try_it.py` | Lab 4 | Which team repeats a player, the league most expensive first, and which teams fall at `MAX_CREDITS = 95` (Gully Strikers, Lahore Lions) |
| `session05_steps.py` | Lab 5 | Steps 1 to 4 (my own error, `find_player`, `validate()`, one bad team does not stop the file) and all five Try-it tasks: catching `DugoutError`, `worst_problem()`, `finally`, case-insensitive ids, "6 of 6 teams refused" |
| `session06_steps.py` | Lab 6 | Steps 1 to 3 on match 1, Your turn 3 (my captain's runs), and the five Try-it tasks: leading scorers, `bowler_card`, dots and wides, the most expensive over, saving and reloading every sample team |

The other labs' Try-it tasks are built into the code itself:

| Lab | Task | Where |
|---|---|---|
| Lab 1 | `is_bowler`, `can_afford` | `Player` in `ali_dugout/models.py` |
| Lab 2 | `most_expensive`, remaining budget | `FantasyTeam.most_expensive`, `FantasyTeam.remaining_credits` |
| Lab 4 | duplicate rule, ranking both ways | `rules.check_no_duplicates`, `League.rank_teams(reverse=True)` |
| Lab 7 | `GET /franchises`, `max_credits`, several roles, docstrings | `ali_dugout/api.py`: `/players?role=BAT&role=AR&max_credits=7` |
| Lab 8 | `/teams/{id}/credits`, 409 for a repeated name, problems one object per rule, `max_length` on `player_ids`, my two illegal teams | `ali_dugout/api.py`, `my_bad_teams.md` |
