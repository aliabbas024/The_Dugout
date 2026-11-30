"""Lab 8 (Week 2, Session 8), Part 1: the tea shop takes orders by POST.

    uvicorn shop:app --reload          (from this folder, with the venv active)

POST /orders with {"item": "paratha", "qty": 2, "table": 4}   -> 201, total 240
    "item": "lassi"          -> 404, our own message
    qty missing              -> 422, Field required          (Pydantic, not us)
    "qty": "two"             -> 422, Input should be a valid integer
    "qty": 50                -> 422, Input should be less than or equal to 20
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Tea Shop")

PRICES = {"chai": 80, "coffee": 150, "paratha": 120}
orders = {}


class OrderIn(BaseModel):
    """The shape of the JSON body that POST /orders expects."""

    item: str = Field(min_length=1)
    qty: int = Field(ge=1, le=20)
    table: int


@app.get("/hello")
def hello():
    """Say that the shop is open."""
    return {"shop": "open", "items": len(PRICES), "orders": len(orders)}


@app.get("/price/{item}")
def price(item: str):
    """Return the price of one item, or 404."""
    if item not in PRICES:
        raise HTTPException(status_code=404, detail=f"We do not sell {item}")
    return {"item": item, "price": PRICES[item]}


@app.post("/orders", status_code=201)
def place_order(order: OrderIn):
    """Take an order. 201 if we can make it, 404 if we do not sell it."""
    if order.item not in PRICES:
        raise HTTPException(status_code=404, detail=f"We do not sell {order.item}")

    order_id = len(orders) + 1
    total = PRICES[order.item] * order.qty
    orders[order_id] = {"order_id": order_id, **order.model_dump(), "total": total}
    return orders[order_id]


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    """One order by id, or 404."""
    if order_id not in orders:
        raise HTTPException(status_code=404, detail=f"No order with id {order_id}")
    return orders[order_id]
