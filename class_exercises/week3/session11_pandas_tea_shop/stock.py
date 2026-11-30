"""Session 11, slide 11: missing is not zero.

pandas leaves NaN out of the sum, the mean and the count. Filling it with 0 turns
"nobody rated this" into "everybody hated this".

    python stock.py
"""

import pandas as pd

stock = pd.DataFrame({
    "item": ["chai", "paratha", "lassi"],
    "rating": [4.6, None, 4.1],
})

honest = stock["rating"].mean()
filled = stock["rating"].fillna(0).mean()
rated = stock["rating"].count()

print(round(honest, 2))   # 4.35
print(round(filled, 2))   # 2.9  -- a third lower, on a fact that was never there
print(rated)              # 2

assert (round(honest, 2), round(filled, 2), rated) == (4.35, 2.9, 2)
