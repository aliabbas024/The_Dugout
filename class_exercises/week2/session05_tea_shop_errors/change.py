"""Section 1.7: raise, refusing to continue.

The second call raises on purpose. It is caught here so the script ends cleanly;
remove the try to see the two-level traceback from the lab.
"""


def change_due(paid, bill):
    """Return the change owed."""
    if paid < bill:
        raise ValueError(f"Paid {paid} but the bill is {bill}")
    return paid - bill


print(change_due(500, 320))
try:
    print(change_due(100, 320))
except ValueError as error:
    print("Refused:", error)
