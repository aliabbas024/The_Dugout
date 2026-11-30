"""Section 1.2: watch an error happen. This file crashes on the prices["lassi"] line, on purpose.

    python shop_crash.py
"""

prices = {"chai": 80, "coffee": 150, "paratha": 120}

print(prices["chai"])
print(prices["lassi"])
print("Thank you, come again")   # never runs
