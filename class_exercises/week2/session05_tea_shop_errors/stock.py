"""Section 1.9: errors of your own, with a base class and evidence attached."""


class ShopError(Exception):
    """Base class for every error this shop raises."""


class OutOfStockError(ShopError):
    """Raised when an item is on the menu but finished for the day."""

    def __init__(self, item):
        super().__init__(f"{item} is finished for today")
        self.item = item


try:
    raise OutOfStockError("paratha")
except ShopError as error:            # the parent's name catches the child
    print("Caught:", error)
    print("The item was:", error.item)
