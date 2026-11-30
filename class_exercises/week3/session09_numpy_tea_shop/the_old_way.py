"""Session 9, slide 6: three questions about an innings, answered with three loops.

Nothing here is wrong. It is fifteen lines for three questions of twelve numbers,
which is why the rest of the session uses NumPy instead.

    python the_old_way.py
"""

runs = [1, 1, 0, 4, 1, 1, 0, 1, 0, 6, 4, 4]

total = 0
for ball in runs:
    total = total + ball

fours = 0
for ball in runs:
    if ball == 4:
        fours = fours + 1

sixes = 0
for ball in runs:
    if ball == 6:
        sixes = sixes + 1

print("total:", total)
print("fours:", fours)
print("sixes:", sixes)

# The same three answers with NumPy, one line each, for comparison.
import numpy as np  # noqa: E402  (imported late on purpose: the loops come first)

arr = np.array(runs)
print("numpy:", arr.sum(), (arr == 4).sum(), (arr == 6).sum())
assert (total, fours, sixes) == (arr.sum(), (arr == 4).sum(), (arr == 6).sum()) == (23, 3, 1)
