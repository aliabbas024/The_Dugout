"""Lab 1 (Week 1, Session 1): Players as Objects.

The very first Player class, in one file, before Dugout became a package.

    python main.py
"""


class Player:
    """One real cricketer in the PSL player list."""

    def __init__(self, player_id, name, franchise, role, credits):
        self.player_id = player_id
        self.name = name
        self.franchise = franchise
        self.role = role          # WK, BAT, AR or BOWL
        self.credits = credits    # price in the fantasy game

    def __str__(self):
        return f"{self.name} ({self.franchise}, {self.role}, {self.credits} cr)"

    # --- Try it yourself ---------------------------------------------------------------

    def is_bowler(self):
        """True if this player is a specialist bowler."""
        return self.role == "BOWL"

    def can_afford(self, budget):
        """True if the player costs no more than budget."""
        return self.credits <= budget


# Part E: six players, at least one from each role.
babar = Player("P089", "Babar Azam", "Peshawar Zalmi", "BAT", 10.5)
shaheen = Player("P068", "Shaheen Shah Afridi", "Lahore Qalandars", "BOWL", 10.5)
rizwan = Player("P122", "Mohammad Rizwan", "Rawalpindiz", "WK", 10.5)
faheem = Player("P027", "Faheem Ashraf", "Islamabad United", "AR", 9.5)
fakhar = Player("P056", "Fakhar Zaman", "Lahore Qalandars", "BAT", 8.5)
haris = Player("P066", "Haris Rauf", "Lahore Qalandars", "BOWL", 7.5)

for player in [babar, shaheen, rizwan, faheem, fakhar, haris]:
    print(player)

print()
print("Is Shaheen a bowler?", shaheen.is_bowler())
print("Is Babar a bowler?", babar.is_bowler())
print("babar.can_afford(10):", babar.can_afford(10))   # False: he costs 10.5
print("haris.can_afford(10):", haris.can_afford(10))

# The captain from my paper XI
captain = faheem
print("\nMy captain:", captain)
