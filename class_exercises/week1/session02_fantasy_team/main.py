"""Lab 2 (Week 1, Session 2): the FantasyTeam class, still in one file.

    python main.py

Part A and B of the lab are git commands (init, add, commit, push), not code.
"""


class Player:
    """One real cricketer in the PSL player list."""

    def __init__(self, player_id, name, franchise, role, credits):
        self.player_id = player_id
        self.name = name
        self.franchise = franchise
        self.role = role
        self.credits = credits

    def __str__(self):
        return f"{self.name} ({self.franchise}, {self.role}, {self.credits} cr)"


class FantasyTeam:
    """A fantasy XI picked by one person."""

    BUDGET = 100

    def __init__(self, team_name, owner):
        self.team_name = team_name
        self.owner = owner
        self.players = []
        self.captain = None
        self.vice_captain = None

    def add_player(self, player):
        self.players.append(player)

    def total_credits(self):
        total = 0
        for player in self.players:
            total = total + player.credits
        return total

    def count_by_role(self):
        counts = {"WK": 0, "BAT": 0, "AR": 0, "BOWL": 0}
        for player in self.players:
            counts[player.role] = counts[player.role] + 1
        return counts

    def set_captain(self, captain, vice_captain):
        self.captain = captain
        self.vice_captain = vice_captain

    def __str__(self):
        size = len(self.players)
        cost = self.total_credits()
        return f"{self.team_name} (owner: {self.owner}, {size} players, {cost} cr)"

    # --- Try it yourself ---------------------------------------------------------------

    def most_expensive(self):
        """The player with the highest credits."""
        return max(self.players, key=lambda player: player.credits)

    def remaining_budget(self):
        """How many of the 100 credits are left."""
        return self.BUDGET - self.total_credits()


# Part D: my XI, typed in by hand (Session 3 loads it from a file instead).
faheem = Player("P027", "Faheem Ashraf", "Islamabad United", "AR", 9.5)
farhan = Player("P072", "Sahibzada Farhan", "Multan Sultans", "WK", 10.5)
fakhar = Player("P056", "Fakhar Zaman", "Lahore Qalandars", "BAT", 8.5)
vince = Player("P091", "JM Vince", "Peshawar Zalmi", "BAT", 9.0)
rossouw = Player("P108", "RR Rossouw", "Quetta Gladiators", "BAT", 7.0)
shafique = Player("P054", "Abdullah Shafique", "Lahore Qalandars", "BAT", 8.5)
khushdil = Player("P042", "Khushdil Shah", "Karachi Kings", "AR", 8.0)
raza = Player("P065", "Sikandar Raza", "Lahore Qalandars", "AR", 10.0)
haris = Player("P066", "Haris Rauf", "Lahore Qalandars", "BOWL", 7.5)
abbas = Player("P045", "Abbas Afridi", "Karachi Kings", "BOWL", 10.0)
shaheen = Player("P068", "Shaheen Shah Afridi", "Lahore Qalandars", "BOWL", 10.5)

team = FantasyTeam("Ali XI", "Ali")
for player in [faheem, farhan, fakhar, vince, rossouw, shafique, khushdil, raza, haris, abbas, shaheen]:
    team.add_player(player)
team.set_captain(faheem, farhan)

print(team)
print("Roles:", team.count_by_role())
print("Captain:", team.captain)
print("Vice-captain:", team.vice_captain)
print("Most expensive:", team.most_expensive())
print("Credits left:", team.remaining_budget())
