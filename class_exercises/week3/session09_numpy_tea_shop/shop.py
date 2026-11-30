"""Session 9, slides 8-14: NumPy on a tea shop's numbers.

Each block is one slide. Run it and compare with "What you should see".

    python shop.py
"""

import numpy as np


def whole_array_maths():
    """Slide 8: maths happens to the whole array at once."""
    takings = np.array([1200, 950, 1800, 2100, 0])
    print(takings.sum())      # 6050
    print(takings.max())      # 2100
    print(takings * 2)        # [2400 1900 3600 4200    0]
    print(takings + 100)      # [1300 1050 1900 2200  100]


def arrays_line_up():
    """Slide 9: two arrays of the same length line up, position with position."""
    price = np.array([120, 80, 250, 60])
    sold = np.array([14, 30, 6, 45])
    revenue = price * sold
    print(revenue)            # [1680 2400 1500 2700]
    print(revenue.sum())      # 8280


def comparisons():
    """Slide 11: comparing an array gives an array of True and False."""
    bill = np.array([120, 80, 250, 60, 250, 310])
    print(bill > 200)         # [False False  True False  True  True]
    print(bill == 250)        # [False False  True False  True False]


def counting_is_adding():
    """Slide 12: True counts as 1, so counting is just adding."""
    bill = np.array([120, 80, 250, 60, 250, 310])
    big = bill > 200
    print(big.sum())              # 3    how many
    print((bill == 250).sum())    # 2
    print(bill[big])              # [250 250 310]   the bills themselves
    print(bill[big].sum())        # 810  what they add up to


def where_and_cumsum():
    """Slide 14: np.where is an if for a whole array; np.cumsum is a running total."""
    bill = np.array([120, 800, 250, 1500, 60])
    bonus = np.where(bill >= 1000, 100, 0)
    print(bonus)              # [  0   0   0 100   0]
    print(np.cumsum(bill))    # [ 120  920 1170 2670 2730]


if __name__ == "__main__":
    for demo in (whole_array_maths, arrays_line_up, comparisons, counting_is_adding, where_and_cumsum):
        print(f"--- {demo.__doc__.splitlines()[0]}")
        demo()
        print()
