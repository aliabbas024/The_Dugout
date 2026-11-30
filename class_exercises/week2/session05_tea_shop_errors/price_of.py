"""Your turn 2: a price lookup that never crashes. No if, no .get(): only try/except."""


def price_of(prices, item):
    """The price of an item, or "not on the menu"."""
    try:
        return prices[item]
    except KeyError:
        return "not on the menu"
    except TypeError:
        # If you finish early: prices is None (None cannot be indexed)
        return "the shop has no menu today"


prices = {"chai": 80, "coffee": 150}
print(price_of(prices, "chai"))
print(price_of(prices, "lassi"))
print(price_of(prices, "coffee"))
print(price_of(None, "chai"))
