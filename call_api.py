"""Call the Dugout API the way another program would (Session 8).

Start the server in one terminal:   uvicorn ali_dugout.api:app
then run this in a second one:      python call_api.py

Nothing here imports the dugout package: it only talks HTTP, exactly as a phone app would.
"""

import json

import requests

BASE = "http://127.0.0.1:8000"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def short(reply):
    """The part of a reply worth printing on one line."""
    body = reply.json()
    if reply.status_code == 201:
        return f"team_id {body['team_id']}, {body['credits_used']} credits used"
    detail = body.get("detail")
    if isinstance(detail, dict):
        return "; ".join(detail["problems"])
    return detail


def main():
    try:
        print(requests.get(f"{BASE}/health", timeout=5).json())
    except requests.ConnectionError:
        print(f"Nothing is listening on {BASE}. Start it with: uvicorn ali_dugout.api:app")
        return

    bowlers = requests.get(f"{BASE}/players", params={"role": "BOWL"}, timeout=5).json()
    print(f"{bowlers['count']} bowlers in the pool")

    print("\nThe three good teams")
    for team in load("data/good_teams.json"):
        reply = requests.post(f"{BASE}/teams", json=team, timeout=5)
        print(f"  {reply.status_code}  {team['team_name']}: {short(reply)}")

    print("\nThe six bad teams")
    for team in load("data/bad_teams.json"):
        reply = requests.post(f"{BASE}/teams", json=team, timeout=5)
        print(f"  {reply.status_code}  {team['team_name']}: {short(reply)}")

    reply = requests.get(f"{BASE}/teams/1", timeout=5)
    print(f"\nGET /teams/1 -> {reply.status_code}: {reply.json().get('team_name')}")
    print(f"GET /teams/99 -> {requests.get(f'{BASE}/teams/99', timeout=5).status_code}")


if __name__ == "__main__":
    main()
