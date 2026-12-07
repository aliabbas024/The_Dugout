# Class exercises (not part of Dugout)

Practice code from the slides and handouts of Weeks 1 to 4 that is **not** part of the
Dugout package: the early single-file versions of Player and FantasyTeam, and the tea-shop
warm-ups for errors, JSON, FastAPI, NumPy and pandas. Dugout itself lives in `dugout/`
at the repo root and does not import anything from here.

Run any script from its own folder:

```
cd class_exercises/week2/session05_tea_shop_errors
python menu.py
```

The two tea-shop APIs are servers, so start them with uvicorn from their folder (venv active):

```
cd class_exercises/week2/session08_tea_shop_orders
uvicorn shop:app --reload          # then http://127.0.0.1:8000/docs
python try_orders.py               # in a second terminal: the lab's five orders
```

Scripts that have an answer on the slide `assert` it or print it, so you can compare.

The Dugout parts of each lab (the steps and the "Try it yourself" tasks that use the real
player pool, teams and match files) are in the Dugout repo itself, under `scripts/labs/`.

## Week 1

| Folder | File | Lab | What it is |
|---|---|---|---|
| `session01_players_as_objects` | `main.py` | Lab 1 | The first `Player` class, six players, `__str__`; **Try it yourself**: `is_bowler`, `can_afford`, my captain |
| `session02_fantasy_team` | `main.py` | Lab 2 | `Player` + `FantasyTeam` in one file with my XI typed in; **Try it yourself**: `most_expensive`, `remaining_budget` |
| `session03_reading_csv` | `read_players.py` | Lab 3, Part B | What `csv.DictReader` returns: every value is text until you convert it |

Session 4 has no stand-alone exercises: everything in it is Dugout work (rules, League).

## Week 2

| Folder | File | Lab section | What it is |
|---|---|---|---|
| `session05_tea_shop_errors` | `shop_crash.py` | 1.2 | A `KeyError` stopping the program, on purpose |
| | `shop.py` | 1.4 | The same shop with `try` / `except KeyError` |
| | `scratch.py` | **Your turn 1** | Three errors: `KeyError`, `ZeroDivisionError`, `FileNotFoundError` (`python scratch.py 2` shows one uncaught) |
| | `menu.py` | 1.5 | `try`, `except`, `else`, `finally` |
| | `price_of.py` | **Your turn 2** | A lookup with no `if` and no `.get()`, plus the `None` menu |
| | `change.py` | 1.7 | `raise ValueError` when the customer underpays |
| | `stock.py` | 1.9 | `ShopError` and `OutOfStockError`: a base class and evidence on the error |
| `session06_tea_shop_json` | `order.py` | 1.2 | `json.dumps` and `json.loads`; `True` ↔ `true`, `None` ↔ `null` |
| | `round_trip.py` | **Your turn 1** | My team as JSON text and back (3 ids, not 103 characters) |
| | `nest.py` | 1.4 + **Your turn 2** | Data inside data: Karachi, 2, 32 |
| | `extras.py` | 1.5 | `.get(key, default)` where a key may be missing |
| `session07_tea_shop_api` | `shop.py` | Lab 7, Part 2 | First FastAPI server: `/hello`, `/greet` (query parameters), `/price/{item}` with a 404 (**Your turn 1**) |
| `session08_tea_shop_orders` | `shop.py` | Lab 8, Part 1 | `POST /orders` with a Pydantic `OrderIn`: 201, 404, and three 422s |
| | `try_orders.py` | Lab 8, 1.3 | Sends the lab's five orders and prints each status code |

Session 7A (Understanding APIs) is slides only, with no code to write.

## Week 3

| Folder | File | Slides | What it is |
|---|---|---|---|
| `session09_numpy_tea_shop` | `the_old_way.py` | S9 slide 6 | Three loops for three questions, then the NumPy one-liners |
| | `shop.py` | S9 slides 8–14 | Whole-array maths, arrays lining up, True/False arrays, `np.where`, `np.cumsum` |
| | `scratch.py` | S9 slides 10, 13 | **Your turn**: the till (2205 / 1200 / 367.5 / 1800) and questions about one array (3 / 1910 / 1 / 0.5) |
| `session11_pandas_tea_shop` | `shop.py` | S11 slides 5–10 | DataFrame basics, `head/shape/info/describe`, filtering, `value_counts` |
| | `tea_shop_week.py` | S11 slide 9 | **Your turn**: a week at the tea shop (850 cups, three busy days) |
| | `stock.py` | S11 slide 11 | Missing is not zero (4.35 vs 2.9) |
| `session12_groupby_merge` | `shop_groupby.py` | S12 slides 4–5 | The long way vs `groupby`, and named `agg` |
| | `merge_demo.py` | S12 slide 8 | `how="inner"` loses halwa, `how="left"` keeps it |
| | `deliveries_groupby.py` | S12 slide 6 | **Your turn**: runs per team, per-batter table, most runs conceded (reads `data/deliveries.csv`) |

Session 10 has no stand-alone exercises: everything in it is Dugout work
(`dugout/points.py`, the API endpoint, and the seven rule decisions in
`docs/fantasy_rules.md`).

## Week 4

See [week4/README.md](week4/README.md): the Session 13 rule-break record, the Session 14
three-tests exercise with answers, and the Session 14 prompts.
