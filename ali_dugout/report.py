"""The season report and the class leaderboard (Session 12, Deliverable 3).

Two tables, two different questions:

    build_report()       LAST season, player by player: who is worth their credits.
    class_leaderboard()  THIS season, team by team: who is winning the league.

Run it from the repo root:

    python -m ali_dugout.report      # prints both tables and writes report.csv
    python check_report.py           # compares them with the reference
"""

from pathlib import Path

import numpy as np
import pandas as pd

from .loader import DATA_DIR, load_players, load_teams
from .matches import load_season
from .points import (
    BOWLED_OR_LBW_BONUS,
    CATCH_POINTS,
    DEFAULT_ROLE,
    DUCK_PENALTY,
    FOUR_BONUS,
    HAUL_BONUS,
    MAIDEN_POINTS,
    POINTS_PER_RUN,
    POINTS_PER_WICKET,
    RUN_OUT_POINTS,
    RUNS_BONUS,
    SIX_BONUS,
    STUMPING_POINTS,
    team_season_points,
)
from .season import conceded_by_bowler, load_deliveries
from .tally import BOWLER_WICKETS, player_roles

REPORT_CSV = Path(__file__).resolve().parent.parent / "report.csv"
BALLS_PER_OVER = 6

COUNT_COLUMNS = [
    "runs", "balls_faced", "fours", "sixes", "dismissed",
    "conceded", "legal_balls", "wickets", "bowled_or_lbw", "maidens",
    "catches", "stumpings", "run_outs",
]

REPORT_COLUMNS = [
    "player", "matches", "runs", "balls_faced", "strike_rate", "fours", "sixes",
    "wickets", "overs_bowled", "runs_conceded", "economy", "maidens",
    "catches", "stumpings", "run_outs",
    "batting_points", "bowling_points", "fielding_points", "total_points",
    "credits", "points_per_credit",
]

KEYS = ["match_id", "player"]


# ---------------------------------------------------------------------------
# per_match_tallies: four groupbys, joined
# ---------------------------------------------------------------------------

def _batting_tallies(deliveries):
    """match_id, player -> runs, balls_faced, fours, sixes (one row per batter per match)."""
    batting = deliveries.assign(
        four=deliveries["runs_off_bat"] == 4,
        six=deliveries["runs_off_bat"] == 6,
    )
    return batting.groupby(["match_id", "batter"]).agg(
        runs=("runs_off_bat", "sum"),
        balls_faced=("legal_ball", "sum"),
        fours=("four", "sum"),
        sixes=("six", "sum"),
    ).rename_axis(KEYS)


def _dismissals(deliveries):
    """match_id, player -> dismissed. The man out may be the non-striker (a run out)."""
    out = deliveries[deliveries["player_out"] != ""]
    return (
        out.groupby(["match_id", "player_out"]).size().gt(0)
        .rename("dismissed").rename_axis(KEYS).to_frame()
    )


def _bowling_tallies(deliveries):
    """match_id, player -> conceded, legal_balls, wickets, bowled_or_lbw (run outs excluded)."""
    bowling = deliveries.assign(
        conceded=conceded_by_bowler(deliveries),
        credited=deliveries["wicket_kind"].isin(BOWLER_WICKETS),
        bowled_or_lbw=deliveries["wicket_kind"].isin(["bowled", "lbw"]),
    )
    return bowling.groupby(["match_id", "bowler"]).agg(
        conceded=("conceded", "sum"),
        legal_balls=("legal_ball", "sum"),
        wickets=("credited", "sum"),
        bowled_or_lbw=("bowled_or_lbw", "sum"),
    ).rename_axis(KEYS)


def _maiden_tallies(deliveries):
    """match_id, player -> maidens. A maiden is a fact about an over, so group one level deeper."""
    overs = deliveries.assign(conceded=conceded_by_bowler(deliveries)).groupby(
        ["match_id", "innings", "bowler", "over"]
    ).agg(conceded=("conceded", "sum"), legal_balls=("legal_ball", "sum"))
    overs["maiden"] = (overs["conceded"] == 0) & (overs["legal_balls"] >= BALLS_PER_OVER)
    return (
        overs.groupby(["match_id", "bowler"])["maiden"].sum()
        .rename("maidens").rename_axis(KEYS).to_frame()
    )


def _fielding_tallies(deliveries):
    """match_id, player -> catches, stumpings, run_outs.

    A caught and bowled names no fielder, so the catch goes to the bowler (decision 4).
    For a run out the file names the first fielder only, who gets the 6 (decision 5).
    """
    kind = deliveries["wicket_kind"]
    catch = kind.isin(["caught", "caught and bowled"])
    credited_to = np.where(catch & (deliveries["fielder"] == ""), deliveries["bowler"], deliveries["fielder"])
    fielding = pd.DataFrame({
        "match_id": deliveries["match_id"],
        "player": credited_to,
        "catches": catch,
        "stumpings": kind == "stumped",
        "run_outs": kind == "run out",
    })
    fielding = fielding[(fielding["player"] != "") & (fielding[["catches", "stumpings", "run_outs"]].any(axis=1))]
    return fielding.groupby(KEYS)[["catches", "stumpings", "run_outs"]].sum()


def per_match_tallies(deliveries):
    """One row per match per player, with every count the scoring rules need.

    Scoring happens per match because a milestone is earned in one innings and a haul
    in one match; summing the season first would hand out bonuses nobody earned.
    Gaps after the outer join mean "did not do that", so they are filled with 0 here.
    """
    parts = [
        _batting_tallies(deliveries),
        _dismissals(deliveries),
        _bowling_tallies(deliveries),
        _maiden_tallies(deliveries),
        _fielding_tallies(deliveries),
    ]
    tallies = pd.concat(parts, axis=1, join="outer")
    tallies[COUNT_COLUMNS] = tallies[COUNT_COLUMNS].fillna(0).astype(int)
    tallies["dismissed"] = tallies["dismissed"].astype(bool)
    return tallies.reset_index()


# ---------------------------------------------------------------------------
# The same rules as points.py, a column at a time
# ---------------------------------------------------------------------------

def bonus_column(values, table):
    """highest_bonus for a whole column: np.select takes the first true condition."""
    return np.select([values >= threshold for threshold, _ in table],
                     [bonus for _, bonus in table], default=0)


def add_match_points(tallies, roles):
    """The tallies with batting_points, bowling_points, fielding_points and total_points.

    Same rules, same order as points.py. roles maps player name -> role; anyone not in
    the pool counts as BAT (decision 7), which only matters for the duck rule.
    """
    scored = tallies.copy()
    role = scored["player"].map(roles).fillna(DEFAULT_ROLE)
    duck = (
        scored["dismissed"] & (scored["runs"] == 0)
        & (scored["balls_faced"] > 0) & (role != "BOWL")
    )

    scored["batting_points"] = (
        scored["runs"] * POINTS_PER_RUN
        + scored["fours"] * FOUR_BONUS
        + scored["sixes"] * SIX_BONUS
        + bonus_column(scored["runs"], RUNS_BONUS)
        + np.where(duck, DUCK_PENALTY, 0)
    )
    scored["bowling_points"] = (
        scored["wickets"] * POINTS_PER_WICKET
        + scored["bowled_or_lbw"] * BOWLED_OR_LBW_BONUS
        + scored["maidens"] * MAIDEN_POINTS
        + bonus_column(scored["wickets"], HAUL_BONUS)
    )
    scored["fielding_points"] = (
        scored["catches"] * CATCH_POINTS
        + scored["stumpings"] * STUMPING_POINTS
        + scored["run_outs"] * RUN_OUT_POINTS
    )
    scored["total_points"] = scored["batting_points"] + scored["bowling_points"] + scored["fielding_points"]
    return scored


# ---------------------------------------------------------------------------
# The report
# ---------------------------------------------------------------------------

def _rate(numerator, denominator, scale):
    """numerator / denominator * scale, empty (NaN) where the denominator is 0."""
    return (numerator / denominator.where(denominator > 0) * scale).round(2)


def _credits_table(players):
    """name -> credits for this season's pool."""
    return pd.DataFrame(
        [{"player": p.name, "credits": p.credits} for p in players.values()]
    ).drop_duplicates("player")


def build_report(deliveries, players):
    """Last season, one row per player, sorted by total points (highest first).

    A LEFT merge with the credits keeps all 127 players: the 49 who have left the
    league keep their runs, and their credits and points per credit stay empty.
    """
    scored = add_match_points(per_match_tallies(deliveries), player_roles(players))

    sums = ["runs", "balls_faced", "fours", "sixes", "wickets", "legal_balls", "conceded",
            "maidens", "catches", "stumpings", "run_outs",
            "batting_points", "bowling_points", "fielding_points", "total_points"]
    season = scored.groupby("player")[sums].sum()
    season["matches"] = scored.groupby("player")["match_id"].nunique()

    season["strike_rate"] = _rate(season["runs"], season["balls_faced"], 100)
    season["economy"] = _rate(season["conceded"], season["legal_balls"], BALLS_PER_OVER)
    season["overs_bowled"] = (season["legal_balls"] / BALLS_PER_OVER).round(1)
    season = season.rename(columns={"conceded": "runs_conceded"}).reset_index()

    report = season.merge(_credits_table(players), on="player", how="left")
    report["points_per_credit"] = (report["total_points"] / report["credits"]).round(2)

    report = report.sort_values(["total_points", "player"], ascending=[False, True])
    return report[REPORT_COLUMNS].reset_index(drop=True)


def best_value(report, min_points=200):
    """Players with at least min_points, sorted by points per credit (highest first).

    Players with no credits (no longer in the league) cannot be bought, so they drop out.
    """
    buyable = report[(report["total_points"] >= min_points) & report["credits"].notna()]
    return buyable.sort_values("points_per_credit", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# The leaderboard
# ---------------------------------------------------------------------------

def class_leaderboard(teams, matches, roles):
    """This season's class table, highest total first, scored by team_season_points only."""
    rows = []
    for team in teams:
        scored = team_season_points(team, matches, roles)
        rows.append({
            "owner": team.owner,
            "team_name": team.team_name,
            "players": len(team.players),
            "total_points": scored["total"],
        })
    table = pd.DataFrame(rows).sort_values("total_points", ascending=False).reset_index(drop=True)
    table.insert(0, "rank", range(1, len(table) + 1))
    return table


def main():
    """Build both tables, print them, and save the report to report.csv (no index column)."""
    players = load_players()
    report = build_report(load_deliveries(), players)
    report.to_csv(REPORT_CSV, index=False)

    pd.set_option("display.width", 160)
    print(f"Last season: {len(report)} players ({report['credits'].notna().sum()} still in the league)")
    print(report.head(10).to_string(index=False))
    print(f"\nSaved to {REPORT_CSV.name}")

    print("\nBest value (200+ points), points per credit:")
    print(best_value(report)[["player", "total_points", "credits", "points_per_credit"]]
          .head(10).to_string(index=False))

    teams = load_teams(DATA_DIR / "class_teams.csv", players)
    print("\nClass leaderboard, this season:")
    print(class_leaderboard(teams, load_season(), player_roles(players)).to_string(index=False))


if __name__ == "__main__":
    main()
