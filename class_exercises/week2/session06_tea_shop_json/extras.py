"""Section 1.5: the key that is sometimes not there. .get() where missing is allowed."""

order = {"item": "paratha", "qty": 2}

print(order.get("qty", 1))
print(order.get("extras", {}))
print(order.get("extras", {}).get("chutney", "none"))

try:
    print(order["extras"])
except KeyError as error:
    print("Without .get():", type(error).__name__, error)
