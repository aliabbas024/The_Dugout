"""Your turn 1: a round trip with my own team."""

import json

team = {"team_name": "Ali XI", "owner": "Ali", "player_ids": ["P027", "P072", "P056"]}

text = json.dumps(team, indent=2)
print(text)

back = json.loads(text)
print(len(back["player_ids"]))     # 3, the list. len(text) would be the length of the text.
print(len(text), "characters of text")
