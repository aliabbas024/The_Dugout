"""Section 1.4 and Your turn 2: data inside data."""

shop = {
    "name": "Student Biryani",
    "branches": [
        {"city": "Lahore", "tables": [4, 6, 6]},
        {"city": "Karachi", "tables": [8, 8]},
    ],
}

print(shop["name"])
print(shop["branches"][0]["city"])
print(shop["branches"][0]["tables"][2])

# One loop per level
for branch in shop["branches"]:
    for seats in branch["tables"]:
        print(branch["city"], seats)

print("--- Your turn 2 ---")
print(shop["branches"][1]["city"])                       # Karachi

karachi = [b for b in shop["branches"] if b["city"] == "Karachi"][0]
print(len(karachi["tables"]))                            # 2

total = 0
for branch in shop["branches"]:
    for seats in branch["tables"]:
        total = total + seats
print(total)                                             # 32
