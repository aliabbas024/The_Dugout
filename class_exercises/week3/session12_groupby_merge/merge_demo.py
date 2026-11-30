"""Session 12, slide 8: inner keeps the overlap, left keeps your rows.

An inner join drops halwa without a word. Check the row count before and after
every merge.

    python merge_demo.py
"""

import pandas as pd

sold = pd.DataFrame({"item": ["chai", "paratha", "halwa"], "cups": [400, 120, 25]})
prices = pd.DataFrame({"item": ["chai", "paratha", "nihari"], "price": [50, 120, 350]})

inner = sold.merge(prices, on="item", how="inner")
left = sold.merge(prices, on="item", how="left")

print(f"sold has {len(sold)} rows")
print(f"\n--- how='inner': {len(inner)} rows (halwa is gone)")
print(inner)
print(f"\n--- how='left': {len(left)} rows (halwa kept, price NaN)")
print(left)

assert len(inner) == 2 and "halwa" not in set(inner["item"])
assert len(left) == 3 and left.loc[left["item"] == "halwa", "price"].isna().all()
