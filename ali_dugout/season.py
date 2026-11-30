"""Questions asked of a whole season with pandas (Session 11, Deliverable 3).

The data is data/deliveries.csv: LAST season's PSL, every ball, 7,672 rows. Last season
because it is finished, which is what you want when judging who is worth their credits.

Columns: match_id, date, venue, innings, batting_team, bowling_team, over (0-19),
ball_in_over, batter, bowler, non_striker, runs_off_bat, extras, wides, noballs, byes,
legbyes, total_runs, legal_ball, wicket_kind, player_out, fielder.

Run it from the repo root (with -m, so the package imports resolve):

    python -m ali_dugout.season
"""

import pandas as pd

from .loader import DATA_DIR
from .tally import BOWLER_WICKETS

DELIVERIES_CSV = DATA_DIR / "deliveries.csv"
TEXT_COLUMNS = ["wicket_kind", "player_out", "fielder"]
BALLS_PER_OVER = 6

# Phase name -> (first over, last over + 1). Overs are numbered from 0.
PHASES = {"powerplay": (0, 6), "middle": (6, 15), "death": (15, 20)}


def load_deliveries(path=DELIVERIES_CSV):
    """The deliveries file as a DataFrame, with the empty wicket columns read as ''."""
    return pd.read_csv(path).fillna({column: "" for column in TEXT_COLUMNS})


def add_flags(deliveries):
    """A copy with is_four, is_six, is_wicket and is_dot added.

    is_dot uses total_runs, not runs_off_bat: a leg bye scores nothing off the bat but
    is not a dot ball.
    """
    flagged = deliveries.copy()
    flagged["is_four"] = flagged["runs_off_bat"] == 4
    flagged["is_six"] = flagged["runs_off_bat"] == 6
    flagged["is_wicket"] = flagged["wicket_kind"] != ""
    flagged["is_dot"] = flagged["total_runs"] == 0
    return flagged


def most_sixes(deliveries, how_many=5):
    """Batters with the most sixes, highest first. Expect Hassan Nawaz, 28."""
    sixes = deliveries[deliveries["runs_off_bat"] == 6]
    return sixes["batter"].value_counts().head(how_many)


def most_dot_balls(deliveries, how_many=5):
    """Bowlers with the most dot balls, highest first. Expect Shaheen Shah Afridi, 114."""
    dots = deliveries[deliveries["total_runs"] == 0]
    return dots["bowler"].value_counts().head(how_many)


def highest_scoring_venue(deliveries):
    """Venue -> total_runs, matches, runs_per_match, sorted by the rate, not the total.

    Expect Rawalpindi first at 364.2 a match, and Gaddafi (most runs overall) last.
    """
    venues = deliveries.groupby("venue").agg(
        total_runs=("total_runs", "sum"),
        matches=("match_id", "nunique"),
    )
    venues["runs_per_match"] = (venues["total_runs"] / venues["matches"]).round(1)
    return venues.sort_values("runs_per_match", ascending=False)


def run_rate(deliveries):
    """Runs per over: all runs divided by legal balls, times six. Not the mean of anything."""
    legal_balls = deliveries["legal_ball"].sum()
    if legal_balls == 0:
        return float("nan")
    return deliveries["total_runs"].sum() / legal_balls * BALLS_PER_OVER


def run_rate_by_phase(deliveries):
    """Run rate in the powerplay, middle and death overs. Expect 9.14, 8.36, 10.97."""
    rates = {}
    for phase, (first, end) in PHASES.items():
        in_phase = deliveries[(deliveries["over"] >= first) & (deliveries["over"] < end)]
        rates[phase] = round(run_rate(in_phase), 2)
    return pd.Series(rates, name="run_rate")


def batting_table(deliveries):
    """Batter -> runs and balls faced (legal balls only: wides and no-balls are not faced)."""
    return deliveries.groupby("batter").agg(
        runs=("runs_off_bat", "sum"),
        balls_faced=("legal_ball", "sum"),
    )


def strike_rates(deliveries, min_balls=200):
    """Batters who faced at least min_balls, fastest first. Expect Hassan Nawaz, 163.52."""
    table = batting_table(deliveries)
    table = table[table["balls_faced"] >= min_balls].copy()
    table["strike_rate"] = (table["runs"] / table["balls_faced"] * 100).round(2)
    return table.sort_values("strike_rate", ascending=False)


def wickets_by_bowler(deliveries, how_many=5):
    """Leading wicket-takers. Run outs are not the bowler's. Expect Shaheen Shah Afridi, 19."""
    credited = deliveries[deliveries["wicket_kind"].isin(BOWLER_WICKETS)]
    return credited["bowler"].value_counts().head(how_many)


# ---------------------------------------------------------------------------
# Questions of my own (Session 11, step 6)
# ---------------------------------------------------------------------------

def best_against(deliveries, opponent, min_balls=30, how_many=5):
    """Who scores fastest against one particular team (batters facing at least min_balls)."""
    against = deliveries[deliveries["bowling_team"] == opponent]
    return strike_rates(against, min_balls=min_balls).head(how_many)


def conceded_by_bowler(deliveries):
    """Runs charged to the bowler on each ball: off the bat, wides and no-balls.

    Byes and leg byes went past the bat and are not his fault.
    """
    return deliveries["runs_off_bat"] + deliveries["wides"] + deliveries["noballs"]


def death_over_economy(deliveries, min_balls=60, how_many=5):
    """Which bowlers go for the most in the death overs (overs 16-20), worst first."""
    first, end = PHASES["death"]
    death = deliveries[(deliveries["over"] >= first) & (deliveries["over"] < end)].copy()
    death["conceded"] = conceded_by_bowler(death)
    table = death.groupby("bowler").agg(
        conceded=("conceded", "sum"),
        legal_balls=("legal_ball", "sum"),
    )
    table = table[table["legal_balls"] >= min_balls].copy()
    table["economy"] = (table["conceded"] / table["legal_balls"] * BALLS_PER_OVER).round(2)
    return table.sort_values("economy", ascending=False).head(how_many)


def setting_vs_chasing(deliveries):
    """Run rate and strike rate when setting a target (innings 1) and chasing (innings 2)."""
    rows = {}
    for innings, label in ((1, "setting"), (2, "chasing")):
        part = deliveries[deliveries["innings"] == innings]
        faced = part["legal_ball"].sum()
        rows[label] = {
            "run_rate": round(run_rate(part), 2),
            "strike_rate": round(part["runs_off_bat"].sum() / faced * 100, 2) if faced else float("nan"),
            "wickets": int((part["wicket_kind"] != "").sum()),
        }
    return pd.DataFrame.from_dict(rows, orient="index")


def main():
    """Print the six answers (and my own three), loading the file only once."""
    deliveries = add_flags(load_deliveries())
    print(
        f"Last season: {len(deliveries)} balls, {deliveries['match_id'].nunique()} matches, "
        f"{deliveries['venue'].nunique()} grounds"
    )

    sections = [
        ("1. Most sixes", most_sixes(deliveries, 3)),
        ("2. Most dot balls", most_dot_balls(deliveries, 3)),
        ("3. Highest scoring ground (per match, not in total)", highest_scoring_venue(deliveries)),
        ("4. Run rate by phase", run_rate_by_phase(deliveries)),
        ("5. Fastest scorers (200+ balls)", strike_rates(deliveries).head(5)),
        ("6. Most wickets (run outs excluded)", wickets_by_bowler(deliveries)),
        ("Mine: fastest against Lahore Qalandars (30+ balls)",
         best_against(deliveries, "Lahore Qalandars")),
        ("Mine: most expensive at the death (60+ balls)", death_over_economy(deliveries)),
        ("Mine: setting a target vs chasing one", setting_vs_chasing(deliveries)),
    ]
    for heading, answer in sections:
        print()
        print(heading)
        print(answer.to_string())


if __name__ == "__main__":
    main()
