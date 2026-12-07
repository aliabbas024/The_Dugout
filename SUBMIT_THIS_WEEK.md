# Week 4 â€“ what to submit (Deliverable 4 due Tuesday 8 December 2026, 11:59 pm)

All the code and writing is done and tested in `D:\The_Dugout` (mirrored in
`D:\ali_dugout_repo`). It is committed, tagged v1.0 and pushed. What is left needs you: match 13, a classmate
(stranger test), the class form, and reading your own code.

## What was done

| Brief item | Where | Status |
|---|---|---|
| 29 named tests written (plus 4 Lab 14 tests and 1 extra twist test) | `tests/test_scoring.py`, `test_team_rules.py`, `test_json.py`, `test_api.py`, `test_twist.py`, `test_scoring_ai.py` | 34 written, 0 empty; `pytest -q tests` â†’ 122 passed |
| At least 2 tests on the twist | `tests/test_twist.py` | 3 |
| `check_tests.py` | repo root (course file, unchanged) | 4 of 4 breaks caught, "requirement: met" |
| Twist: Auto-pick | `dugout/twist.py`, `GET /autopick`, `GET /teams/{id}/suggest` | legal XI, 85 credits, 2,734 pts vs Ali XI 1,411 |
| README from the template, 7 headings | `README.md` | real commands and real API responses |
| AI_NOTES.md | repo root | one line per use, honest |
| requirements.txt includes pytest and httpx | `requirements.txt` | yes |
| .venv / __pycache__ / .pytest_cache not committed | `.gitignore` | yes |
| Demo script and request body | `docs/DEMO_SCRIPT.md`, `docs/demo_team.json` | ready |
| Final match support | `score.py data/matches/match_13.json`, everything reads all match files | ready, but match_13 was not in the zips |
| Class practice (not Dugout) | `class_exercises/week4/` | Session 13 break record, Session 14 three-tests + answers, prompts |

Checked as a stranger: the files git would commit were copied into an empty folder, a new
venv was created, `pip install -r requirements.txt` was run, and then: 122 tests pass,
check_tests 4/4, check_points 42/42, check_report matches, `python -m dugout.season` works,
and the server started with `uvicorn dugout.api:app` answered `/autopick` and
`/teams/1/suggest` with the numbers in the README.

**One structural change:** the real code now lives in `dugout/` (the course's name), and
`ali_dugout/` only points at it. `check_tests.py` edits `dugout/points.py` and
`dugout/rules.py` directly, so it could not test your rules while the code lived in
`ali_dugout/`. Everything that imported `ali_dugout` still works.

## 1. Commit, tag and push: DONE (7 Dec 2026)

Committed as `84fe28c` ("Week 4: pytest suite, auto-pick twist, README and AI notes"),
tagged `v1.0`, pushed. Checked afterwards: the repo is **public**, the Tags list shows
`v1.0`, and the README opens without logging in.

Before pushing, the exact files git commits were run from an empty folder with a fresh venv:
122 tests pass, check_tests 4 of 4 (requirement met), check_points 42/42, check_report
"your leaderboard is the official leaderboard", `python -m dugout.season` runs.

## 2. The stranger test (needs a classmate)

Swap repo links with a classmate. They clone into an empty folder, follow `README.md`
exactly, and open a GitHub issue on your repo for anything that stopped them. When it runs,
they sign off in an issue. That issue is brief check 6, and only they can write it.

## 3. Portfolio website (also required: the instructor said the Deliverable 4 submission must include it)

Your portfolio is the React site in `D:\Class\Advanced Phyton\portfolio-react`
(the older plain `portfolio\` folder is replaced by it; ignore that one). Open
`portfolio-react\README.md`: fill in every `FILL IN` in `src\content.js` (email, LinkedIn,
degree, university, résumé), push the folder to its **own** GitHub repo, and import that
repo on Vercel (it detects Vite on its own). **Done:** it is live at https://portfolio-ten-fawn-89bg19c7ee.vercel.app (repo: https://github.com/aliabbas024/portfolio). Every push to `main` redeploys it.

## 4. The final match (match 13): DONE (8 Dec 2026)

Taken from Cricsheet (the source of the course files, which are byte-identical to it):
PSL 2026 match 14, Rawalpindiz v Multan Sultans, saved unchanged as
`data/matches/match_13.json`. Scored, report run, 122 tests pass, check_tests 4 of 4.
Ali XI scored 147 in it (all from vice-captain Sahibzada Farhan) and finishes **4th on
1,558**. Pushed to `main`.

**Tag moved:** `v1.0` now points at `0bdfa3e`, the commit with match 13 (pushed 8 Dec).

If your instructor releases a different match 13, replace the file and rerun the tests.

## 5. Class form (copy and paste)

- **Repository link:** https://github.com/aliabbas024/The_Dugout
- **Tag:** v1.0
- **Portfolio link:** https://portfolio-ten-fawn-89bg19c7ee.vercel.app
- **Note:**
  > Tests: 34 written, 122 passing; check_tests.py catches 4 of 4 rule breaks. Twist:
  > auto-pick (GET /autopick and GET /teams/{id}/suggest), a legal XI on 85 credits scoring
  > 3,063 points over 13 matches (my team: 1,558, 4th). Match 13 was taken from Cricsheet
  > (PSL 2026 match 14), the same source as the course files.

## 6. Before you submit: read your own code

The brief: "Be able to explain every line you submit. I ask about one line after your
demo, and I choose it." `AI_NOTES.md` says honestly that this work was written with Claude.
Read `dugout/twist.py`, the five test files and `docs/DEMO_SCRIPT.md` (it has answers to
the likely questions) until you can explain them yourself.

## Already past, or done in class

- **Transfers for the final weekend** were due Friday 4 December (JSON in the class group).
- **The demo** was Sunday 6 December in class. If you have not given it, ask your instructor;
  `docs/DEMO_SCRIPT.md` is the three-minute script.
- **Live AI exercises** (warm-up question, lazy vs aimed prompt in three tools, scorecard):
  the prompts are written in `class_exercises/week4/session14_prompts.md`, but running them
  in your own AI tools and filling in the scorecard is yours.

