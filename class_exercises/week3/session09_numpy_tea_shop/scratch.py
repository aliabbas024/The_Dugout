"""Session 9, "Your turn" exercises (slides 10 and 13): six bills at the end of the day.

    python scratch.py

Every answer is checked against the one on the slide, so a wrong answer stops with an
AssertionError rather than printing something plausible.
"""

import numpy as np

bills = np.array([120, 450, 80, 1200, 260, 95])


def till():
    """Slide 10: a till at the end of the day."""
    # 1. Total takings, the biggest bill and the average.
    total, biggest, average = bills.sum(), bills.max(), bills.mean()
    print("total:", total, " biggest:", biggest, " average:", average)
    assert (total, biggest, average) == (2205, 1200, 367.5)

    # 2. Every bill with 10% off. bills itself must not change.
    discounted = bills * 0.9
    print("10% off:", discounted)
    print("originals, unchanged:", bills)
    assert list(bills) == [120, 450, 80, 1200, 260, 95]

    # 3. What if every customer had spent 300?
    if_all_spent_300 = np.full(len(bills), 300).sum()
    print("if everyone spent 300:", if_all_spent_300)
    assert if_all_spent_300 == 1800


def questions_about_one_array():
    """Slide 13: questions about one array."""
    over_200 = bills > 200

    count_over_200 = over_200.sum()               # 1. how many bills over 200
    sum_over_200 = bills[over_200].sum()          # 2. what they add up to
    exactly_80 = (bills == 80).sum()              # 3. how many were exactly 80
    fraction_over_200 = over_200.sum() / len(bills)   # 4. fraction over 200 (or over_200.mean())

    print("over 200:", count_over_200, " sum:", sum_over_200,
          " exactly 80:", exactly_80, " fraction:", fraction_over_200)
    assert (count_over_200, sum_over_200, exactly_80, fraction_over_200) == (3, 1910, 1, 0.5)


if __name__ == "__main__":
    print("--- Till at the end of the day")
    till()
    print()
    print("--- Questions about one array")
    questions_about_one_array()
    print()
    print("All answers match the slides.")
