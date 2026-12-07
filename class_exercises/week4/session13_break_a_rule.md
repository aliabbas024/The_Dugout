# Session 13: break a rule and watch a test go red

Lab 13, "Before the break": change the fifty bonus in `dugout/points.py` from 16 to 20
(`(50, 16)` → `(50, 20)`), run `pytest -q tests`, then put the 16 back.

Result with the bonus broken:

```
FAILED tests/test_scoring.py::test_fifty_earns_sixteen_and_not_twenty_four
FAILED tests/test_scoring_ai.py::test_fifty_singles_score_sixty_six
FAILED tests/test_points.py::BattingRuleTests::test_highest_bonus_only
FAILED tests/test_points.py::BattingRuleTests::test_shamyl_hussain_by_hand
FAILED tests/test_points.py::EngineTests::test_class_season_totals
FAILED tests/test_points.py::EngineTests::test_points_endpoint_function
FAILED tests/test_points.py::EngineTests::test_shadab_khan_match_8
FAILED tests/test_api_endpoints.py::ApiHttpTests::test_team_points
FAILED tests/test_season_and_report.py::ReportTests::test_leaderboard_is_the_official_one
FAILED tests/test_season_and_report.py::ReportTests::test_matches_reference
10 failed, 112 passed
```

The test named after the rule, `test_fifty_earns_sixteen_and_not_twenty_four`, went red, so
it tests what its name says. With 16 put back: `122 passed`.

`python check_tests.py` does the same for four rules automatically:

```
fifty bonus 16 -> 20              caught by 10 test(s)
duck penalty removed              caught by 4 test(s)
franchise limit 7 -> 9            caught by 7 test(s)
captain multiplier removed        caught by 7 test(s)

4 of 4 breaks were caught by your tests.
```
