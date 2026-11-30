"""Session 12, slides 4-5: groupby and agg on the tea shop.

Three things go into every groupby: what you split by (branch), what you measure
(cups), and how you squash it (sum).

    python shop_groupby.py
"""

import pandas as pd

sales = pd.DataFrame({
    "day": ["Mon", "Tue", "Wed", "Thu", "Fri"],
    "branch": ["Model Town", "Model Town", "Johar Town", "Johar Town", "Model Town"],
    "cups": [240, 190, 310, 280, 420],
})
sales["rupees"] = sales["cups"] * 50

print("--- The long way")
long_way = {}
for branch in sales["branch"].unique():
    rows = sales[sales["branch"] == branch]
    long_way[branch] = rows["cups"].sum()
    print(branch, long_way[branch])

print("\n--- groupby, one line")
one_line = sales.groupby("branch")["cups"].sum()
print(one_line)
assert one_line.to_dict() == long_way

print("\n--- agg: several answers, with names you choose")
summary = sales.groupby("branch").agg(
    cups=("cups", "sum"),
    rupees=("rupees", "sum"),
    days_open=("day", "nunique"),
)
summary["price_per_cup"] = summary["rupees"] / summary["cups"]
print(summary)
