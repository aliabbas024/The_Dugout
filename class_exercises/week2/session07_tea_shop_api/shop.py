"""Lab 7 (Week 2, Session 7): a tea shop API, the first server before Dugout's.

    uvicorn shop:app --reload          (from this folder, with the venv active)

Then open http://127.0.0.1:8000/docs
    /hello                      {"shop": "open", "items": 3}
    /greet?name=Ali&loud=true   {"message": "WELCOME, ALI"}
    /price/chai                 {"item": "chai", "price": 80}
    /price/lassi                404 {"detail": "We do not sell lassi"}
"""

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Tea Shop")

PRICES = {"chai": 80, "coffee": 150, "paratha": 120}


@app.get("/hello")
def hello():
    """Say that the shop is open."""
    return {"shop": "open", "items": len(PRICES)}


@app.get("/greet")
def greet(name: str = "friend", loud: bool = False):
    """Greet somebody by name. loud=true shouts."""
    message = f"Welcome, {name}"
    if loud:
        message = message.upper()
    return {"message": message}


@app.get("/price/{item}")
def price(item: str):
    """Return the price of one item, or 404 (Your turn 1, fixed in section 2.5)."""
    if item not in PRICES:
        raise HTTPException(status_code=404, detail=f"We do not sell {item}")
    return {"item": item, "price": PRICES[item]}
