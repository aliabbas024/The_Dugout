# Fantasy rules (frozen for Deliverable 3)

## Scoring

| Discipline | Rule | Points |
|---|---|---|
| Batting | every run off the bat (extras are not the batter's) | 1 each |
| | every four / every six | +1 / +2 |
| | 30, 50 or 100 runs in one innings, **highest bonus only** | +8 / +16 / +32 |
| | out for 0 after facing a ball, unless role is BOWL | −2 |
| Bowling | every wicket credited to the bowler | 25 |
| | each of those that was bowled or lbw | +8 |
| | every maiden over (six legal balls, nothing conceded) | +12 |
| | 3, 4 or 5 wickets in one match, **highest only** | +4 / +8 / +16 |
| Fielding | catch / stumping / run out | 8 / 12 / 6 |
| Team | captain / vice-captain, applied once per match | ×2 / ×1.5 |

Economy earns nothing; it is only reported.

## The seven decisions (Session 10), in my own words

1. **Super over** – ignored completely. It decides a tie; it is not part of the innings.
   *(tally.py skips innings marked `super_over`.)*
2. **Wides and no-balls** – never count as a ball faced, and the runs from them are
   charged to the bowler, because the bowler caused them and the batter didn't.
   *(tally.py: `legal_ball` is 0, `conceded` includes them.)*
3. **Run out** – not a wicket for anybody's bowling figures. The fielder who did it
   gets 6. *(tally.py: `run out` is not in `BOWLER_WICKETS`.)*
4. **Caught and bowled** – the bowler is the catcher, so the bowler gets the catch
   points as well as the wicket. *(tally.py, and `report._fielding_tallies` via `np.where`.)*
5. **Run out with two fielders** – only the first fielder named gets the 6.
   One event, one reward. *(tally.py takes `fielders[0]`.)*
6. **No-result match** – still scored, on whatever was actually bowled.
   *(points.score_match skips nothing.)*
7. **Player not in players.csv** – treated as role BAT. Nobody could have picked them,
   and the role only matters for the duck rule. *(points.score_match:
   `roles.get(name, "BAT")`; report.add_match_points does the same with `fillna`.)*

In Week 4 each of these becomes a test.
