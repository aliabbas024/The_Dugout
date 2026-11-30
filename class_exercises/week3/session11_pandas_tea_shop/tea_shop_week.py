"""Session 11, slide 9 "Your turn": a week at the tea shop.

    python tea_shop_week.py
"""

import pandas as pd

sales = pd.DataFrame({
    "day": ["Mon", "Tue", "Wed", "Thu", "Fri"],
    "branch": ["Model Town", "Model Town", "Johar Town", "Johar Town", "Model Town"],
    "cups": [240, 190, 310, 280, 420],
})

# 1. head(), shape and describe()
print(sales.head())          # the first rows: what one row looks like
print(sales.shape)           # (5, 3): five days, three columns, so all of it loaded
print(sales.describe())      # cups: count 5, mean 288, min 190, max 420; nothing odd
print()

# 2. Cups sold by Model Town in the week (not every branch: that would be 1440)
model_town_cups = sales.loc[sales["branch"] == "Model Town", "cups"].sum()
print("Model Town cups:", model_town_cups)
assert model_town_cups == 850

# 3. Which days sold more than 250 cups?
busy_days = sales.loc[sales["cups"] > 250, "day"]
print("Days over 250:", list(busy_days))
assert list(busy_days) == ["Wed", "Thu", "Fri"]

# 4. rupees at 50 a cup, and busy on days over 250
sales["rupees"] = sales["cups"] * 50
sales["busy"] = sales["cups"] > 250
print()
print(sales)
assert sales["busy"].sum() == 3
