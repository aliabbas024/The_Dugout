"""Section 1.2: from dict to JSON text, and back."""

import json

order = {"item": "paratha", "qty": 2, "paid": True, "note": None}

text = json.dumps(order, indent=2)
print(text)
print(type(text))

text = '{"item": "paratha", "qty": 2, "paid": true, "note": null}'
order = json.loads(text)
print(order)
print(type(order))
print(order["qty"] + 1)        # 3: JSON remembers that qty is a number
