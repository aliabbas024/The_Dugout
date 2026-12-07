# Three tests: my answers (Lab 14, Part 2)

The four questions: 1 does it run? 2 does it test my code or invented code? 3 does it match
the rules sheet, number for number? 4 can it ever fail?

| Test | Result | Which question it fails | Which rule it gets wrong |
|---|---|---|---|
| `test_a_fifty_earns_sixteen` | passes | none | none: highest bonus only, a fifty is +16 |
| `test_a_fifty_is_worth_seventy_four` | **fails** (`assert 66 == 74`) | 3: the test is wrong, not the code | Adds the 50 and 30 bonuses together. The rules sheet says highest bonus only: 50 + 16 = 66 |
| `test_batting_points_are_a_number` | passes | 4: it can never fail | None in particular. The `try/except` swallows the only real assert, and "is a number" is true for any answer, right or wrong |

Then I broke the fifty bonus (16 → 20 in `dugout/points.py`) and ran all three again:

```
test_a_fifty_earns_sixteen            FAILED   <- noticed the break
test_a_fifty_is_worth_seventy_four    FAILED   <- still failing, for its own wrong reason
test_batting_points_are_a_number      PASSED   <- noticed nothing, green the whole time
```

The third one is the dangerous one: it would have shipped. `check_tests.py` exists to catch
exactly this kind of test in the real suite. The fifty bonus was put back to 16 afterwards.
