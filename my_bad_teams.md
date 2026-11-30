# My two illegal teams (Deliverable 2, Part B2)

Two teams I invented, each breaking a different rule that none of the six course teams in
`data/bad_teams.json` breaks. Both start from my own XI (Ali XI) and change one thing.
The replies below were recorded from the running API (`uvicorn ali_dugout.api:app`) with
`POST /teams`.

## 1. Mirror Image: captain and vice-captain are the same player

The squad is legal. Only the captaincy is wrong: Faheem Ashraf is named as both captain and
vice-captain, so he would earn the 2x and the 1.5x bonus at once.

```json
{
  "team_name": "Mirror Image",
  "owner": "Ali",
  "player_ids": ["P027", "P072", "P056", "P091", "P108", "P054",
                 "P042", "P065", "P066", "P045", "P068"],
  "captain": "P027",
  "vice_captain": "P027"
}
```

Reply: **400 Bad Request**

```json
{
  "detail": {
    "message": "Mirror Image is not a legal team",
    "problems": [
      "Captain and vice-captain must be different players"
    ],
    "rules": [
      {
        "rule": "captain_vice_distinct",
        "message": "Captain and vice-captain must be different players"
      }
    ]
  }
}
```

## 2. Clone Army: the same player picked twice

Abbas Afridi (P045) is replaced by a second copy of Haris Rauf (P066). The team still has 11
entries, 4 bowlers and is under budget (96.5 credits), so every rule from class passes. Only
the duplicate-player rule I added in Deliverable 1 (B1) catches it.

```json
{
  "team_name": "Clone Army",
  "owner": "Ali",
  "player_ids": ["P027", "P072", "P056", "P091", "P108", "P054",
                 "P042", "P065", "P066", "P066", "P068"],
  "captain": "P027",
  "vice_captain": "P072"
}
```

Reply: **400 Bad Request**

```json
{
  "detail": {
    "message": "Clone Army is not a legal team",
    "problems": [
      "Haris Rauf (P066) is picked 2 times"
    ],
    "rules": [
      {
        "rule": "duplicate_players",
        "message": "Haris Rauf (P066) is picked 2 times"
      }
    ]
  }
}
```

## Other replies worth knowing

| Request | Status | Why |
|---|---|---|
| The same legal team posted twice | 409 Conflict | team names are unique (my rule) |
| `player_ids` sent as `"P001;P002"` | 422 | Pydantic: "Input should be a valid list" |
| 50 player ids | 422 | `max_length=15` on `player_ids`: the wrong shape, not a rule |
| No `owner`, `player_ids`, `captain`… | 422 | each missing field is named |
| `GET /teams/abc` | 422 | `team_id` must be an integer |
| Ghost Player (P999) | 404 | an unknown player is *not found*, not a broken rule |
