"""Send the lab's orders to the running shop and print each status code.

    uvicorn shop:app            (in one terminal)
    python try_orders.py        (in another)
"""

import sys

import requests

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"

BODIES = [
    ("a real order", {"item": "paratha", "qty": 2, "table": 4}),
    ("lassi", {"item": "lassi", "qty": 1, "table": 4}),
    ("qty left out", {"item": "chai", "table": 4}),
    ("qty as text", {"item": "chai", "qty": "two", "table": 4}),
    ("qty of 50", {"item": "chai", "qty": 50, "table": 4}),
]

for label, body in BODIES:
    reply = requests.post(f"{BASE}/orders", json=body, timeout=5)
    detail = reply.json().get("detail", reply.json())
    if isinstance(detail, list):
        detail = f"{detail[0]['loc'][-1]}: {detail[0]['msg']}"
    print(f"{reply.status_code}  {label:14} {detail}")
